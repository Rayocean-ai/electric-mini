<template>
  <view class="home-container">
    <!-- 融合式导航 -->
    <view class="nav-area" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="nav-content">
        <view class="nav-side">
          <view class="notification-wrap" @click="showNotifications">
            <text class="notification-icon">&#x1F514;</text>
            <view class="notification-badge" v-if="notificationCount > 0">{{ notificationCount > 99 ? '99+' : notificationCount }}</view>
          </view>
        </view>
        <text class="header-title">信息系统管理小程序</text>
        <view class="nav-side right">
        </view>
      </view>
    </view>

    <!-- 统计卡片 -->
    <view class="stats-section">
      <view class="stats-grid">
        <view class="stat-card primary">
          <text class="stat-label">网点总数</text>
          <view class="stat-value-row">
            <text class="stat-value">{{ stats.total_sites }}</text>
            <text class="stat-trend up">↑ {{ stats.site_trend }}</text>
          </view>
        </view>
        <view class="stat-card secondary">
          <text class="stat-label">设备总数</text>
          <view class="stat-value-row">
            <text class="stat-value">{{ stats.total_devices }}</text>
            <text class="stat-trend up">↑ {{ stats.device_trend }}</text>
          </view>
        </view>
        <view class="stat-card warning">
          <text class="stat-label">维护中</text>
          <view class="stat-value-row">
            <text class="stat-value">{{ stats.maintenance_devices }}</text>
            <text class="stat-trend down">↑ {{ stats.maintenance_trend }}</text>
          </view>
        </view>
        <view class="stat-card danger">
          <text class="stat-label">故障设备</text>
          <view class="stat-value-row">
            <text class="stat-value">{{ stats.fault_devices }}</text>
            <text class="stat-trend up">↓ {{ Math.abs(stats.fault_trend) }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 设备状态分布 -->
    <view class="chart-section">
      <view class="section-header">
        <text class="section-title">设备状态分布</text>
        <text class="section-link" @click="viewDetails">查看详情</text>
      </view>
      <view class="chart-container">
        <view class="chart-bar">
          <view class="bar-item">
            <view class="bar normal" :style="{ height: getBarHeight('normal') }"></view>
            <text class="bar-value">{{ getDeviceStatusValue('normal') }}</text>
            <text class="bar-label">正常</text>
          </view>
          <view class="bar-item">
            <view class="bar maintenance" :style="{ height: getBarHeight('maintenance') }"></view>
            <text class="bar-value">{{ getDeviceStatusValue('maintenance') }}</text>
            <text class="bar-label">维护中</text>
          </view>
          <view class="bar-item">
            <view class="bar fault" :style="{ height: getBarHeight('fault') }"></view>
            <text class="bar-value">{{ getDeviceStatusValue('fault') }}</text>
            <text class="bar-label">故障</text>
          </view>
          <view class="bar-item">
            <view class="bar disabled" :style="{ height: getBarHeight('disabled') }"></view>
            <text class="bar-value">{{ getDeviceStatusValue('disabled') }}</text>
            <text class="bar-label">停用</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 快捷功能 -->
    <view class="quick-actions">
      <text class="section-title">快捷功能</text>
      <view class="actions-grid">
        <view class="action-item" v-for="(item, index) in quickActions" :key="index" @click="handleAction(item)">
          <view class="action-icon" :style="{ backgroundColor: item.bgColor }">
            <text>{{ item.icon }}</text>
          </view>
          <text class="action-name">{{ item.name }}</text>
        </view>
      </view>
    </view>

    <!-- 最近任务 -->
    <view class="tasks-section">
      <view class="section-header">
        <text class="section-title">最近任务</text>
        <text class="section-link" @click="viewAllTasks">查看全部</text>
      </view>
      <view class="task-list">
        <view class="task-item" v-for="task in recentTasks" :key="task.id">
          <view class="task-header">
            <text class="task-title">{{ task.title }}</text>
            <text class="task-status" :class="task.status">{{ getStatusText(task.status) }}</text>
          </view>
          <text class="task-info">负责人: {{ task.manager }}</text>
          <text class="task-info" v-if="task.deadline">截止日期: {{ task.deadline }}</text>
          <text class="task-info" v-if="task.complete_date">完成日期: {{ task.complete_date }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { getDashboardStats } from '@/api/dashboard'
import { getUserInfo } from '@/api/auth'
import { pushState, initPush, subscribe } from '@/stores/push'
import { getNotifications, getUnreadCount } from '@/api/push'

const userName = ref('用户')
const statusBarHeight = ref(20)
const userId = ref('1') // 默认用户 ID，实际应从登录信息获取

// 获取状态栏高度
const getStatusBarHeight = () => {
  const sysInfo = uni.getSystemInfoSync()
  statusBarHeight.value = sysInfo.statusBarHeight || 20
}

const stats = ref({
  total_sites: 0,
  total_devices: 0,
  maintenance_devices: 0,
  fault_devices: 0,
  site_trend: 0,
  device_trend: 0,
  maintenance_trend: 0,
  fault_trend: 0,
  device_status_distribution: {
    normal: 0,
    maintenance: 0,
    fault: 0,
    disabled: 0
  },
  recent_tasks: []
})

const recentTasks = computed(() => stats.value.recent_tasks || [])

// 通知数量（未读数）
const notificationCount = computed(() => pushState.unreadCount)

const quickActions = [
  { name: '网点管理', icon: '📍', bgColor: '#E6F7FF', path: '/pages/branch/branch' },
  { name: '设备列表', icon: '⚙️', bgColor: '#E6FFFB', path: '/pages/device/device' },
  { name: '人员管理', icon: '👥', bgColor: '#F5F5F5', path: '/pages/personnel/personnel' },
  { name: '提醒通知', icon: '🔔', bgColor: '#F5F5F5', path: '/pages/profile/notifications' },
  { name: '统计分析', icon: '📊', bgColor: '#F6FFED', path: '' },
  { name: '保养计划', icon: '📝', bgColor: '#F5F5F5', path: '' },
  { name: '巡检记录', icon: '🔧', bgColor: '#FFF7E6', path: '' },
  { name: '系统设置', icon: '⚙️', bgColor: '#F5F5F5', path: '' }
]

// 计算柱状图高度（带数值显示）
const getBarHeight = (type: string) => {
  const distribution = stats.value.device_status_distribution
  const max = Math.max(distribution.normal, distribution.maintenance, distribution.fault, distribution.disabled, 1)
  const value = distribution[type as keyof typeof distribution] || 0
  // 如果最大值为 0，返回 0%，否则计算百分比
  return max === 0 ? '0%' : `${(value / max) * 100}%`
}

// 获取设备状态数值
const getDeviceStatusValue = (type: string) => {
  const distribution = stats.value.device_status_distribution
  return distribution[type as keyof typeof distribution] || 0
}

// 获取状态文本
const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    pending: '待处理',
    completed: '已完成',
    in_progress: '进行中'
  }
  return map[status] || status
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const res = await getDashboardStats()
    stats.value = res
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const res = await getUserInfo()
    userName.value = res.name || res.username
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

// 快捷功能点击
const handleAction = (item: typeof quickActions[0]) => {
  if (item.path) {
    // 判断是否是 tabBar 页面
    const tabBarPages = ['/pages/index/index', '/pages/branch/branch', '/pages/device/device', '/pages/profile/profile']
    if (tabBarPages.includes(item.path)) {
      uni.switchTab({ url: item.path })
    } else {
      uni.navigateTo({ url: item.path })
    }
  } else {
    uni.showToast({ title: `${item.name}功能开发中`, icon: 'none' })
  }
}

// 查看详情
const viewDetails = () => {
  uni.showToast({ title: '查看详情功能开发中', icon: 'none' })
}

// 查看全部任务
const viewAllTasks = () => {
  uni.showToast({ title: '查看全部任务功能开发中', icon: 'none' })
}

// 显示通知
const showNotifications = () => {
  // 跳转到我的-消息通知页面
  uni.navigateTo({ url: '/pages/profile/notifications' })
}

// 跳转到个人中心
const goToProfile = () => {
  uni.showToast({ title: '个人中心功能开发中', icon: 'none' })
}

onMounted(async () => {
  getStatusBarHeight()
  fetchUserInfo()
  fetchStats()
  
  // 初始化推送服务
  initPush(userId.value)
  // 订阅管理员频道（接收所有通知）
  subscribe('admin')
  // 订阅用户专属频道
  subscribe(`user:${userId.value}`)
  
  // 加载历史通知和未读数
  await loadNotificationCount()
})

// 加载通知数量和列表
async function loadNotificationCount() {
  try {
    console.log('[首页] 开始加载通知数量...')
    // 先清空本地通知列表
    pushState.notifications.splice(0, pushState.notifications.length)
    pushState.unreadCount = 0

    console.log('[首页] 调用 getUnreadCount API...')
    const count = await getUnreadCount(userId.value)
    console.log('[首页] API 返回未读数:', count)
    pushState.unreadCount = count
    console.log('[首页] pushState.unreadCount 已设置为:', pushState.unreadCount)

    // 加载历史通知
    console.log('[首页] 调用 getNotifications API...')
    const notifications = await getNotifications(userId.value)
    console.log('[首页] API 返回通知列表:', notifications)
    if (notifications.length > 0) {
      pushState.notifications.push(...notifications.map((n: any) => ({
        id: `hist-${n.id}`,
        type: n.type || 'system_message',
        level: n.level || 'info',
        title: n.title,
        message: n.content || n.message,
        device_id: n.related_id,
        device_name: n.device_name,
        site_id: n.site_id,
        site_name: n.site_name,
        timestamp: n.created_at || n.timestamp || new Date().toISOString(),
        isRead: n.is_read || false
      })))
    }

    console.log('[首页] 最终未读数:', pushState.unreadCount, '历史通知数:', pushState.notifications.length)
  } catch (e) {
    console.error('[首页] 加载通知失败:', e)
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 40rpx;
}

.nav-area {
  background: linear-gradient(135deg, #165DFF, #36CFC9);
}

.nav-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30rpx;
  height: 88rpx;
}

.nav-side {
  width: 64rpx;
  display: flex;
  align-items: center;
}

.nav-side.right {
  justify-content: flex-end;
}

.header-title {
  flex: 1;
  font-size: 34rpx;
  font-weight: bold;
  color: #ffffff;
  text-align: center;
}

.notification-wrap {
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  position: relative;
}

.notification-icon {
  font-size: 40rpx;
}

.notification-badge {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  background: linear-gradient(135deg, #ff6b6b, #ee5a5a);
  color: #fff;
  font-size: 20rpx;
  min-width: 32rpx;
  height: 32rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 8rpx;
  font-weight: bold;
  box-shadow: 0 2rpx 8rpx rgba(255, 107, 107, 0.4);
}

.avatar {
  width: 64rpx;
  height: 64rpx;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  color: #ffffff;
}

.stats-section {
  padding: 30rpx;
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20rpx;
}

.stat-card {
  background: #ffffff;
  border-radius: 16rpx;
  padding: 30rpx;
  border-left: 8rpx solid;
}

.stat-card.primary {
  border-left-color: #165DFF;
  background: #F0F5FF;
}

.stat-card.secondary {
  border-left-color: #36CFC9;
  background: #E6FFFB;
}

.stat-card.warning {
  border-left-color: #FAAD14;
  background: #FFFBE6;
}

.stat-card.danger {
  border-left-color: #FF4D4F;
  background: #FFF2F0;
}

.stat-label {
  font-size: 26rpx;
  color: #666;
  margin-bottom: 16rpx;
  display: block;
}

.stat-value-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.stat-value {
  font-size: 48rpx;
  font-weight: bold;
  color: #333;
}

.stat-trend {
  font-size: 24rpx;
}

.stat-trend.up {
  color: #52C41A;
}

.stat-trend.down {
  color: #FF4D4F;
}

.chart-section,
.quick-actions,
.tasks-section {
  background: #ffffff;
  margin: 0 30rpx 30rpx;
  border-radius: 16rpx;
  padding: 30rpx;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24rpx;
}

.section-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
}

.section-link {
  font-size: 26rpx;
  color: #165DFF;
}

.chart-container {
  height: 300rpx;
  background: #f9f9f9;
  border-radius: 12rpx;
  padding: 30rpx;
}

.chart-bar {
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  height: 100%;
}

.bar-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  justify-content: flex-end;
}

.bar {
  width: 60rpx;
  border-radius: 8rpx 8rpx 0 0;
  min-height: 20rpx;
}

.bar.normal {
  background: #52C41A;
}

.bar.maintenance {
  background: #FAAD14;
}

.bar.fault {
  background: #FF4D4F;
}

.bar.disabled {
  background: #BFBFBF;
}

.bar-value {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 8rpx;
}

.bar-label {
  font-size: 24rpx;
  color: #666;
  margin-top: 8rpx;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20rpx;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 0;
}

.action-icon {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36rpx;
  margin-bottom: 12rpx;
}

.action-name {
  font-size: 24rpx;
  color: #666;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.task-item {
  background: #f9f9f9;
  border-radius: 12rpx;
  padding: 24rpx;
  border: 1rpx solid #eee;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.task-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #333;
}

.task-status {
  font-size: 24rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}

.task-status.pending {
  background: #FFFBE6;
  color: #FAAD14;
}

.task-status.completed {
  background: #F6FFED;
  color: #52C41A;
}

.task-status.in_progress {
  background: #E6F7FF;
  color: #165DFF;
}

.task-info {
  font-size: 26rpx;
  color: #999;
  margin-top: 8rpx;
  display: block;
}
</style>
