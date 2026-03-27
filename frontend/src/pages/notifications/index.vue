<template>
  <view class="container">
    <!-- 顶部导航栏 -->
    <view class="header">
      <text class="title">消息中心</text>
      <view class="actions">
        <text class="action-btn" @click="markAllRead">全部已读</text>
        <text class="action-btn" @click="clearAll">清空</text>
      </view>
    </view>

    <!-- 连接状态 -->
    <view class="status-bar" :class="{ 'connected': pushState.isConnected }">
      <text class="status-dot"></text>
      <text class="status-text">{{ pushState.isConnected ? '实时推送已连接' : '推送未连接' }}</text>
      <text class="unread-badge" v-if="pushState.unreadCount > 0">{{ pushState.unreadCount }}</text>
    </view>

    <!-- 通知列表 -->
    <scroll-view scroll-y class="notification-list">
      <view v-if="pushState.notifications.length === 0" class="empty-state">
        <text class="empty-text">{{ emptyText }}</text>
      </view>

      <view v-for="item in pushState.notifications" :key="item.id" class="notification-item" :class="{
        'unread': !item.isRead,
        'critical': item.level === 'critical',
        'warning': item.level === 'warning'
      }" @click="handleClick(item)">
        <!-- 删除按钮 -->
        <view class="delete-btn" @click.stop="deleteItem(item)">🗑️</view>
        <!-- 类型图标 -->
        <view class="notif-icon" :class="getIconClass(item.type)">
          <text class="icon">{{ getIcon(item.type) }}</text>
        </view>

        <!-- 内容 -->
        <view class="notif-content">
          <view class="notif-header">
            <text class="notif-title">{{ item.title || getTypeName(item.type) }}</text>
            <text class="notif-time">{{ formatTime(item.timestamp) }}</text>
          </view>
          <text class="notif-message">{{ item.message }}</text>
          <view class="notif-meta" v-if="item.device_name || item.site_name">
            <text class="meta-tag" v-if="item.site_name">{{ item.site_name }}</text>
            <text class="meta-tag" v-if="item.device_name">{{ item.device_name }}</text>
          </view>
        </view>

        <!-- 未读标记 -->
        <view class="unread-dot" v-if="!item.isRead"></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { pushState, markAsRead, clearNotifications, subscribe, onPushEvent, initPush } from '@/stores/push'
import { getNotifications, getUnreadCount, markAllRead as apiMarkAllRead, deleteNotification, clearAllNotifications } from '@/api/push'

const userId = '1' // 默认用户 ID

// 空状态文本
const emptyText = computed(() => {
  return '暂无消息'
})

// 类型图标映射
const iconMap: Record<string, string> = {
  device_update: '🔄',
  device_status_change: '⚡',
  fault_alert: '🚨',
  maintenance_reminder: '🔧',
  inspection_reminder: '📋',
  threshold_alert: '⚠️',
  system_message: '📢',
  test_message: '🧪'
}

const typeNames: Record<string, string> = {
  device_update: '设备更新',
  device_status_change: '状态变更',
  fault_alert: '故障告警',
  maintenance_reminder: '保养提醒',
  inspection_reminder: '巡检提醒',
  threshold_alert: '阈值告警',
  system_message: '系统消息',
  test_message: '测试消息'
}

function getIcon(type: string): string {
  return iconMap[type] || '📬'
}

function getIconClass(type: string): string {
  const classMap: Record<string, string> = {
    fault_alert: 'icon-critical',
    threshold_alert: 'icon-warning',
    maintenance_reminder: 'icon-info',
    inspection_reminder: 'icon-info'
  }
  return classMap[type] || ''
}

function getTypeName(type: string): string {
  return typeNames[type] || '消息'
}

function formatTime(timestamp: string): string {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now.getTime() - date.getTime()

  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`

  return `${date.getMonth() + 1}/${date.getDate()}`
}

async function markAllRead() {
  try {
    await apiMarkAllRead(userId)
    markAsRead() // 更新本地状态
    uni.showToast({
      title: '全部标记为已读',
      icon: 'success'
    })
  } catch (e) {
    console.error('[通知页面] 标记全部已读失败:', e)
    uni.showToast({
      title: '操作失败',
      icon: 'none'
    })
  }
}

async function clearAll() {
  uni.showModal({
    title: '确认清空',
    content: '确定要清空所有消息吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          await clearAllNotifications()
          clearNotifications() // 更新本地状态
          uni.showToast({
            title: '已清空',
            icon: 'success'
          })
        } catch (e) {
          console.error('[通知页面] 清空通知失败:', e)
          uni.showToast({
            title: '操作失败',
            icon: 'none'
          })
        }
      }
    }
  })
}

async function deleteItem(item: any) {
  uni.showModal({
    title: '确认删除',
    content: '确定要删除这条消息吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          // 提取真实 ID（去掉 hist-前缀）
          const realId = item.id.toString().replace('hist-', '')
          await deleteNotification(parseInt(realId))
          // 从本地列表移除
          const index = pushState.notifications.findIndex(n => n.id === item.id)
          if (index > -1) {
            pushState.notifications.splice(index, 1)
            if (!item.isRead) {
              pushState.unreadCount = Math.max(0, pushState.unreadCount - 1)
            }
          }
          uni.showToast({
            title: '已删除',
            icon: 'success'
          })
        } catch (e) {
          console.error('[通知页面] 删除通知失败:', e)
          uni.showToast({
            title: '操作失败',
            icon: 'none'
          })
        }
      }
    }
  })
}

function handleClick(item: any) {
  // 标记为已读
  markAsRead(item.id)

  // 根据类型处理点击
  if (item.device_id) {
    // 跳转到设备详情
    uni.navigateTo({
      url: `/pages/device/detail?id=${item.device_id}`
    })
  } else if (item.site_id) {
    // 跳转到网点详情
    uni.navigateTo({
      url: `/pages/branch/detail?id=${item.site_id}`
    })
  }
}

// 监听推送事件
onMounted(async () => {
  // 初始化推送服务
  initPush(userId)

  // 订阅管理员频道（接收所有通知）
  subscribe('admin')
  subscribe(`user:${userId}`)

  // 监听故障告警
  onPushEvent('faultAlert', (data: any) => {
    console.log('[通知页面] 收到故障告警:', data)
  })

  // 加载历史通知
  await loadNotifications()
})

// 加载历史通知
async function loadNotifications() {
  try {
    // 先清空本地通知列表，避免重复
    pushState.notifications.splice(0, pushState.notifications.length)

    const notifications = await getNotifications(userId)
    console.log('[通知页面] 加载历史通知:', notifications)

    // 将历史通知添加到 pushState
    const mappedNotifications = notifications.map((n: any) => ({
      id: `hist-${n.id}`,
      type: n.type || 'system_message',
      level: n.level || 'info',
      title: n.title,
      message: n.content || n.message, // 后端返回 content 字段
      device_id: n.related_id,
      device_name: n.device_name,
      site_id: n.site_id,
      site_name: n.site_name,
      timestamp: n.created_at || n.timestamp || new Date().toISOString(),
      isRead: n.is_read || false
    }))

    pushState.notifications.push(...mappedNotifications)

    // 更新未读数
    const unreadCount = await getUnreadCount(userId)
    pushState.unreadCount = unreadCount
    console.log('[通知页面] 未读数:', unreadCount, '通知总数:', pushState.notifications.length)
  } catch (e) {
    console.error('[通知页面] 加载历史通知失败:', e)
  }
}

onUnmounted(() => {
  // 清理
})
</script>

<style lang="css" scoped>
.container {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 30rpx;
  background-color: #fff;
  border-bottom: 1rpx solid #eee;

  .title {
    font-size: 36rpx;
    font-weight: bold;
    color: #333;
  }

  .actions {
    display: flex;
    gap: 20rpx;

    .action-btn {
      font-size: 28rpx;
      color: #666;
      padding: 8rpx 16rpx;
    }
  }
}

.status-bar {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 16rpx 30rpx;
  background-color: #fff;
  border-bottom: 1rpx solid #eee;

  &.connected {
    .status-dot {
      background-color: #52c41a;
    }
  }

  .status-dot {
    width: 16rpx;
    height: 16rpx;
    border-radius: 50%;
    background-color: #999;
  }

  .status-text {
    font-size: 26rpx;
    color: #666;
    flex: 1;
  }

  .unread-badge {
    background: linear-gradient(135deg, #ff6b6b, #ee5a5a);
    color: #fff;
    font-size: 22rpx;
    padding: 4rpx 12rpx;
    border-radius: 20rpx;
    min-width: 36rpx;
    text-align: center;
  }
}

.notification-list {
  height: calc(100vh - 140rpx);
  padding: 20rpx;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 100rpx 0;

  .empty-text {
    font-size: 28rpx;
    color: #999;
  }
}

.notification-item {
  display: flex;
  gap: 20rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  background-color: #fff;
  border-radius: 16rpx;
  position: relative;

  &.unread {
    background-color: #f0f7ff;

    .notif-title {
      font-weight: bold;
    }
  }

  &.critical {
    border-left: 6rpx solid #ff4d4f;
  }

  &.warning {
    border-left: 6rpx solid #faad14;
  }

  .unread-dot {
    position: absolute;
    top: 24rpx;
    right: 60rpx;
    width: 16rpx;
    height: 16rpx;
    border-radius: 50%;
    background-color: #1890ff;
  }

  .delete-btn {
    position: absolute;
    top: 20rpx;
    right: 20rpx;
    width: 40rpx;
    height: 40rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32rpx;
    opacity: 0.6;
    transition: opacity 0.2s;

    &:active {
      opacity: 1;
    }
  }
}

.notif-icon {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 40rpx;
  flex-shrink: 0;

  &.icon-critical {
    background-color: #fff1f0;
  }

  &.icon-warning {
    background-color: #fff7e6;
  }

  &.icon-info {
    background-color: #e6f7ff;
  }
}

.notif-content {
  flex: 1;
  min-width: 0;
}

.notif-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.notif-title {
  font-size: 30rpx;
  color: #333;
}

.notif-time {
  font-size: 24rpx;
  color: #999;
}

.notif-message {
  font-size: 28rpx;
  color: #666;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}

.notif-meta {
  display: flex;
  gap: 12rpx;
  margin-top: 12rpx;

  .meta-tag {
    font-size: 24rpx;
    color: #1890ff;
    background-color: #e6f7ff;
    padding: 4rpx 12rpx;
    border-radius: 8rpx;
  }
}
</style>
