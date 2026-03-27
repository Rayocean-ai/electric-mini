/**
 * 推送状态管理（不依赖 Pinia）
 * 使用 Vue 3 的 reactive/ref 实现简单状态管理
 */
import { reactive, ref } from 'vue'
import { pushService } from '@/api/push'

export interface PushNotification {
  id: string
  type: string
  level: 'info' | 'warning' | 'critical'
  title?: string
  message?: string
  device_id?: number
  device_name?: string
  site_id?: number
  site_name?: string
  timestamp: string
  isRead: boolean
}

// 状态
export const pushState = reactive({
  isConnected: false,
  notifications: [] as PushNotification[],
  unreadCount: 0,
  stats: null as any
})

// 事件处理器
const eventHandlers: Record<string, Function[]> = {}

// 防止重复初始化
let isInitialized = false
let connectionCheckInterval: ReturnType<typeof setInterval> | null = null

/**
 * 初始化推送服务
 * @param userId 用户ID
 * @param token 认证token
 * @param subDepartment 二级部门名称
 */
export function initPush(userId: string, token?: string, subDepartment?: string) {
  // 防止重复初始化
  if (isInitialized) {
    console.log('[Push] 已连接，跳过')
    return
  }

  isInitialized = true
  pushService.init(userId, token, subDepartment)

  // 监听消息
  pushService.onMessage(handleMessage)

  // 监听连接状态
  connectionCheckInterval = setInterval(() => {
    pushState.isConnected = pushService.isConnected()
  }, 1000)

  console.log('[Push] 推送服务已初始化，用户:', userId, '二级部门:', subDepartment)
}

/**
 * 销毁推送服务（用于退出登录等场景）
 */
export function destroyPush() {
  isInitialized = false
  if (connectionCheckInterval) {
    clearInterval(connectionCheckInterval)
    connectionCheckInterval = null
  }
  pushService.disconnect()
}

/**
 * 处理收到的消息
 */
function handleMessage(message: any) {
  // 过滤系统消息（不显示在通知列表）
  const systemTypes = ['pong', 'connected', 'subscribed', 'unsubscribed', 'error']
  if (systemTypes.includes(message.type)) {
    return
  }
  
  const notification: PushNotification = {
    id: `${message.type}-${message.timestamp}-${Date.now()}`,
    type: message.type,
    level: message.level || 'info',
    title: message.title,
    message: message.message,
    device_id: message.device_id,
    device_name: message.device_name,
    site_id: message.site_id,
    site_name: message.site_name,
    timestamp: message.timestamp,
    isRead: false
  }
  
  // 添加到通知列表（最多保留 50 条）
  pushState.notifications.unshift(notification)
  if (pushState.notifications.length > 50) {
    pushState.notifications.pop()
  }
  
  // 更新未读数
  pushState.unreadCount++
  
  // 特殊处理
  switch (message.type) {
    case 'device_status_change':
      emitEvent('deviceChanged', { deviceId: message.device_id })
      break
    case 'fault_alert':
      emitEvent('faultAlert', message)
      break
  }
}

/**
 * 事件发射
 */
function emitEvent(event: string, data: any) {
  (eventHandlers[event] || []).forEach(handler => handler(data))
}

/**
 * 监听事件
 */
export function onPushEvent(event: string, handler: Function) {
  if (!eventHandlers[event]) {
    eventHandlers[event] = []
  }
  eventHandlers[event].push(handler)
}

/**
 * 订阅频道
 */
export function subscribe(channel: string) {
  pushService.subscribe(channel)
}

/**
 * 取消订阅
 */
export function unsubscribe(channel: string) {
  pushService.unsubscribe(channel)
}

/**
 * 标记为已读
 */
export function markAsRead(id?: string) {
  if (id) {
    const notif = pushState.notifications.find(n => n.id === id)
    if (notif) {
      notif.isRead = true
      pushState.unreadCount = Math.max(0, pushState.unreadCount - 1)
    }
  } else {
    pushState.notifications.forEach(n => n.isRead = true)
    pushState.unreadCount = 0
  }
}

/**
 * 清除通知
 */
export function clearNotifications() {
  pushState.notifications.splice(0)
  pushState.unreadCount = 0
}

/**
 * 获取统计
 */
export async function fetchStats() {
  pushState.stats = await pushService.getStats()
  return pushState.stats
}

/**
 * 断开连接
 */
export function disconnectPush() {
  pushService.disconnect()
  pushState.isConnected = false
}
