<template>
    <view class="container">
        <!-- 选项卡 -->
        <view class="tab-bar">
            <view :class="['tab-item', activeTab === 'alarm' ? 'active' : '']" @click="activeTab = 'alarm'">
                <text>告警消息</text>
                <text class="unread-dot" v-if="alarmUnread > 0"></text>
            </view>
            <view :class="['tab-item', activeTab === 'system' ? 'active' : '']" @click="activeTab = 'system'">
                <text>系统通知</text>
                <text class="unread-dot" v-if="systemUnread > 0"></text>
            </view>
        </view>

        <!-- 告警消息列表 -->
        <scroll-view class="list-section" scroll-y v-if="activeTab === 'alarm'">
            <view :class="['message-item', !item.is_read ? 'unread' : '']" v-for="item in alarmMessages" :key="item.id"
                @click="readMessage('alarm', item)">
                <view class="message-icon alarm">
                    <text>!</text>
                </view>
                <view class="message-content">
                    <view class="message-header">
                        <text class="message-title">{{ item.title }}</text>
                        <text class="message-time">{{ item.time }}</text>
                    </view>
                    <text class="message-desc">{{ item.content }}</text>
                    <view class="message-tag" v-if="item.device_name">
                        <text>{{ item.device_name }}</text>
                    </view>
                </view>
                <view class="delete-btn" @click.stop="deleteMessage('alarm', item)">
                    <text>🗑️</text>
                </view>
            </view>
            <view class="empty" v-if="alarmMessages.length === 0">
                <text>暂无告警消息</text>
            </view>
        </scroll-view>

        <!-- 系统通知列表 -->
        <scroll-view class="list-section" scroll-y v-if="activeTab === 'system'">
            <view :class="['message-item', !item.is_read ? 'unread' : '']" v-for="item in systemMessages" :key="item.id"
                @click="readMessage('system', item)">
                <view class="message-icon system">
                    <text>i</text>
                </view>
                <view class="message-content">
                    <view class="message-header">
                        <text class="message-title">{{ item.title }}</text>
                        <text class="message-time">{{ item.time }}</text>
                    </view>
                    <text class="message-desc">{{ item.content }}</text>
                </view>
                <view class="delete-btn" @click.stop="deleteMessage('system', item)">
                    <text>🗑️</text>
                </view>
            </view>
            <view class="empty" v-if="systemMessages.length === 0">
                <text>暂无系统通知</text>
            </view>
        </scroll-view>

        <!-- 全部已读按钮 -->
        <view class="action-bar"
            v-if="(activeTab === 'alarm' && alarmUnread > 0) || (activeTab === 'system' && systemUnread > 0)">
            <view class="read-all-btn" @click="readAll">
                <text>全部标为已读</text>
            </view>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { get, put, del } from '@/api/request'

interface Message {
    id: number
    title: string
    content: string
    time: string
    is_read: boolean
    device_name?: string
    type?: string
}

const activeTab = ref<'alarm' | 'system'>('alarm')
const alarmMessages = ref<Message[]>([])
const systemMessages = ref<Message[]>([])
const refreshing = ref(false)

const alarmUnread = computed(() => alarmMessages.value.filter(m => !m.is_read).length)
const systemUnread = computed(() => systemMessages.value.filter(m => !m.is_read).length)

// 根据类型获取图标配置
const getIconConfig = (type: string) => {
    const map: Record<string, { icon: string; bg: string; color: string }> = {
        fault: { icon: '⚠️', bg: '#fff2f0', color: '#ff4d4f' },
        inspection: { icon: '🔧', bg: '#fff7e6', color: '#faad14' },
        maintenance: { icon: '📝', bg: '#e6f7ff', color: '#165DFF' },
        system: { icon: '📢', bg: '#f6ffed', color: '#52c41a' },
        task: { icon: '✅', bg: '#f5f5f5', color: '#666' }
    }
    return map[type] || { icon: 'ℹ️', bg: '#e6f7ff', color: '#165DFF' }
}

// 格式化时间
const formatTime = (dateStr: string) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const minutes = Math.floor(diff / 60000)
    const hours = Math.floor(diff / 3600000)
    const days = Math.floor(diff / 86400000)

    if (minutes < 1) return '刚刚'
    if (minutes < 60) return `${minutes}分钟前`
    if (hours < 24) return `${hours}小时前`
    if (days < 7) return `${days}天前`
    return date.toLocaleDateString('zh-CN')
}

// 获取消息列表
const fetchMessages = async () => {
    try {
        const res = await get<{
            items: Array<{
                id: number
                title: string
                content: string
                type: string
                is_read: boolean
                created_at: string
            }>
        }>('/api/notifications')

        const notifications = res.items || []

        // 按类型分组
        alarmMessages.value = notifications
            .filter(n => n.type === 'fault' || n.type === 'inspection')
            .map(n => ({
                id: n.id,
                title: n.title,
                content: n.content,
                time: formatTime(n.created_at),
                is_read: n.is_read,
                type: n.type
            }))

        systemMessages.value = notifications
            .filter(n => n.type === 'system' || n.type === 'maintenance' || n.type === 'task')
            .map(n => ({
                id: n.id,
                title: n.title,
                content: n.content,
                time: formatTime(n.created_at),
                is_read: n.is_read,
                type: n.type
            }))
    } catch (e) {
        console.error('获取通知失败:', e)
        // 模拟数据作为后备
        alarmMessages.value = [
            {
                id: 1,
                title: '设备温度异常告警',
                content: '1号主变压器温度超过阈值，当前温度65°C，请及时检查',
                time: '10分钟前',
                is_read: false,
                device_name: '1号主变压器'
            },
            {
                id: 2,
                title: '设备故障告警',
                content: '进线开关柜出现通信故障，请安排人员现场排查',
                time: '2小时前',
                is_read: false,
                device_name: '进线开关柜'
            },
            {
                id: 3,
                title: '电压波动告警',
                content: '城南变电站电压出现波动，已自动调节',
                time: '昨天 14:30',
                is_read: true,
                device_name: '城南变电站'
            }
        ]
        systemMessages.value = [
            {
                id: 1,
                title: '系统维护通知',
                content: '系统将于本周六凌晨2:00-4:00进行例行维护，届时部分功能可能无法使用',
                time: '今天 09:00',
                is_read: false
            },
            {
                id: 2,
                title: '版本更新',
                content: '系统已更新至V2.0版本，新增设备监控、我的收藏等功能',
                time: '3天前',
                is_read: true
            }
        ]
    }
}

// 阅读消息
const readMessage = async (type: 'alarm' | 'system', item: Message) => {
    item.is_read = true
    try {
        await put(`/api/notifications/${item.id}/read`)
    } catch (e) {
        console.error('标记已读失败:', e)
        item.is_read = false  // 恢复状态
        uni.showToast({ title: '标记失败', icon: 'none' })
        return
    }
    uni.showToast({ title: '已读', icon: 'success' })
}

// 全部已读
const readAll = async () => {
    try {
        await put('/api/notifications/read-all')
        // 成功后更新本地状态
        if (activeTab.value === 'alarm') {
            alarmMessages.value.forEach(m => m.is_read = true)
        } else {
            systemMessages.value.forEach(m => m.is_read = true)
        }
        uni.showToast({ title: '已全部标为已读', icon: 'success' })
    } catch (e) {
        console.error('标记全部已读失败:', e)
        uni.showToast({ title: '操作失败', icon: 'none' })
    }
}

// 删除消息
const deleteMessage = async (type: 'alarm' | 'system', item: Message) => {
    uni.showModal({
        title: '确认删除',
        content: '确定要删除这条通知吗？',
        success: async (res) => {
            if (res.confirm) {
                try {
                    await del(`/api/notifications/${item.id}`)
                    // 成功后从列表中移除
                    if (type === 'alarm') {
                        alarmMessages.value = alarmMessages.value.filter(m => m.id !== item.id)
                    } else {
                        systemMessages.value = systemMessages.value.filter(m => m.id !== item.id)
                    }
                    uni.showToast({ title: '已删除', icon: 'success' })
                } catch (e) {
                    console.error('删除失败:', e)
                    uni.showToast({ title: '删除失败', icon: 'none' })
                }
            }
        }
    })
}

onMounted(() => {
    fetchMessages()
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
}

.tab-bar {
    display: flex;
    background-color: #fff;
    padding: 0 30rpx;
    border-bottom: 1rpx solid #f0f0f0;
}

.tab-item {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 30rpx 0;
    font-size: 30rpx;
    color: #666;
    position: relative;
}

.tab-item.active {
    color: #165DFF;
}

.tab-item.active::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 80rpx;
    height: 4rpx;
    background-color: #165DFF;
    border-radius: 2rpx;
}

.unread-dot {
    width: 16rpx;
    height: 16rpx;
    background-color: #ff4d4f;
    border-radius: 50%;
    margin-left: 8rpx;
}

.list-section {
    padding: 20rpx;
    height: calc(100vh - 180rpx);
}

.message-item {
    display: flex;
    background-color: #fff;
    border-radius: 16rpx;
    padding: 24rpx;
    margin-bottom: 16rpx;
}

.message-item.unread {
    background-color: #f0f5ff;
}

.message-icon {
    width: 80rpx;
    height: 80rpx;
    border-radius: 40rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 20rpx;
    flex-shrink: 0;
}

.message-icon text {
    font-size: 36rpx;
    font-weight: bold;
}

.message-content {
    flex: 1;
    min-width: 0;
}

.message-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 12rpx;
}

.message-title {
    font-size: 30rpx;
    font-weight: bold;
    color: #333;
    flex: 1;
}

.message-time {
    font-size: 24rpx;
    color: #999;
    flex-shrink: 0;
    margin-left: 16rpx;
}

.message-desc {
    font-size: 26rpx;
    color: #666;
    display: block;
    margin-bottom: 12rpx;
    line-height: 1.5;
}

.message-tag {
    display: inline-block;
    padding: 4rpx 16rpx;
    background-color: #f5f5f5;
    border-radius: 6rpx;
}

.message-tag text {
    font-size: 22rpx;
    color: #999;
}

.delete-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16rpx;
    margin-left: 16rpx;
    opacity: 0.6;
    transition: opacity 0.2s;
}

.delete-btn:active {
    opacity: 1;
}

.delete-btn text {
    font-size: 32rpx;
}

.empty {
    text-align: center;
    padding: 80rpx 0;
    color: #999;
    font-size: 28rpx;
}

.action-bar {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    padding: 20rpx 30rpx;
    background-color: #fff;
    box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.read-all-btn {
    background-color: #165DFF;
    border-radius: 44rpx;
    padding: 24rpx 0;
    text-align: center;
}

.read-all-btn text {
    font-size: 30rpx;
    color: #fff;
}
</style>
