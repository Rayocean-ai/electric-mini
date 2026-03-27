/**
 * WebSocket 推送服务
 * 提供设备状态变更、告警、提醒等实时推送功能
 */

type PushMessageType =
  | 'connected'
  | 'device_update'
  | 'device_status_change'
  | 'fault_alert'
  | 'maintenance_reminder'
  | 'inspection_reminder'
  | 'threshold_alert'
  | 'system_message'
  | 'sub_department_message'
  | 'test_message'
  | 'subscribed'
  | 'unsubscribed'
  | 'pong'
  | 'error'

interface PushMessage {
  type: PushMessageType
  level?: 'info' | 'warning' | 'critical'
  device_id?: number
  device_name?: string
  site_id?: number
  site_name?: string
  sub_department?: string
  subscribed_channels?: string[]
  message?: string
  title?: string
  content?: string
  data?: any
  timestamp: string
}

type MessageHandler = (message: PushMessage) => void

class PushService {
  private ws: WebSocket | null = null
  private reconnectTimer: number | null = null
  private heartbeatTimer: number | null = null
  private messageHandlers: MessageHandler[] = []
  private subscribedChannels: Set<string> = new Set()
  private baseUrl: string = ''
  private userId: string | null = null
  private token: string | null = null
  
  // 重连配置
  private reconnectInterval = 3000 // 3 秒
  private maxReconnectInterval = 30000 // 30 秒
  private currentReconnectInterval = 3000

  // 用户二级部门
  private subDepartment: string | null = null

  constructor() {
    // 获取 API 基础 URL - 使用公网地址
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = 'localhost:8889' // 后端 WebSocket 端口
    this.baseUrl = `${protocol}//${host}`
  }

  /**
   * 初始化推送服务
   * @param userId 用户 ID
   * @param token 认证 token
   * @param subDepartment 二级部门名称
   */
  init(userId: string, token?: string, subDepartment?: string) {
    this.userId = userId
    this.token = token || `user:${userId}`
    this.subDepartment = subDepartment || null
    this.connect()
  }
  
  /**
   * 连接 WebSocket
   */
  private connect() {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log('[Push] 已连接，跳过')
      return
    }
    
    try {
      const url = `${this.baseUrl}/ws/push?token=${this.token}`
      console.log('[Push] 正在连接:', url)
      
      this.ws = new WebSocket(url)
      
      this.ws.onopen = () => {
        console.log('[Push] 连接成功')
        this.currentReconnectInterval = this.reconnectInterval
        this.startHeartbeat()
        this.resubscribeChannels()
      }
      
      this.ws.onmessage = (event) => {
        try {
          const message: PushMessage = JSON.parse(event.data)
          console.log('[Push] 收到消息:', message)

          // 保存二级部门信息（从连接成功消息中获取）
          if (message.type === 'connected' && message.sub_department) {
            this.subDepartment = message.sub_department
            console.log('[Push] 已记录二级部门:', this.subDepartment)
          }

          this.handleMessage(message)
        } catch (e) {
          console.error('[Push] 消息解析失败:', e)
        }
      }
      
      this.ws.onclose = (event) => {
        console.log('[Push] 连接关闭:', event.code, event.reason)
        this.stopHeartbeat()
        this.scheduleReconnect()
      }
      
      this.ws.onerror = (error) => {
        console.error('[Push] 连接错误:', error)
      }
      
    } catch (e) {
      console.error('[Push] 连接失败:', e)
      this.scheduleReconnect()
    }
  }
  
  /**
   * 处理收到的消息
   */
  private handleMessage(message: PushMessage) {
    // 通知所有处理器
    this.messageHandlers.forEach(handler => {
      try {
        handler(message)
      } catch (e) {
        console.error('[Push] 消息处理异常:', e)
      }
    })
    
    // 特殊消息处理
    switch (message.type) {
      case 'fault_alert':
        // 故障告警：播放提示音 + 显示通知
        this.playAlertSound()
        this.showNotification(message)
        break
      case 'threshold_alert':
        // 阈值告警
        if (message.level === 'warning') {
          this.showNotification(message)
        }
        break
      case 'system_message':
        // 系统消息
        this.showNotification(message)
        break
    }
  }
  
  /**
   * 显示系统通知
   */
  private showNotification(message: PushMessage) {
    // UniApp 通知
    uni.showToast({
      title: message.message || message.title || '新消息',
      icon: message.level === 'critical' ? 'error' : 'none',
      duration: 5000
    })
    
    // 如果有 title 和 content，显示更详细的通知
    if (message.title && message.content) {
      uni.showModal({
        title: message.title,
        content: message.content,
        showCancel: false,
        confirmText: '知道了'
      })
    }
  }
  
  /**
   * 播放告警提示音
   */
  private playAlertSound() {
    // 可以添加提示音播放逻辑
    // 目前先通过震动提醒（如果设备支持）
    if (uni.vibrateShort) {
      uni.vibrateShort({
        type: 'heavy'
      })
    }
  }
  
  /**
   * 安排重连
   */
  private scheduleReconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
    }
    
    console.log(`[Push] ${this.currentReconnectInterval / 1000}秒后重连...`)
    
    this.reconnectTimer = setTimeout(() => {
      this.connect()
    }, this.currentReconnectInterval) as unknown as number
    
    // 指数退避
    this.currentReconnectInterval = Math.min(
      this.currentReconnectInterval * 2,
      this.maxReconnectInterval
    )
  }
  
  /**
   * 开始心跳
   */
  private startHeartbeat() {
    this.stopHeartbeat()
    
    this.heartbeatTimer = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.send({ action: 'ping' })
      }
    }, 30000) as unknown as number // 30 秒心跳
  }
  
  /**
   * 停止心跳
   */
  private stopHeartbeat() {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer)
      this.heartbeatTimer = null
    }
  }
  
  /**
   * 重新订阅频道
   */
  private resubscribeChannels() {
    this.subscribedChannels.forEach(channel => {
      this.send({ action: 'subscribe', channel })
    })
  }
  
  /**
   * 发送消息
   */
  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    } else {
      console.warn('[Push] 连接未就绪，消息发送失败')
    }
  }
  
  /**
   * 订阅频道
   * @param channel 频道名，如 device:1, site:2, admin
   */
  subscribe(channel: string) {
    this.subscribedChannels.add(channel)
    this.send({ action: 'subscribe', channel })
  }
  
  /**
   * 取消订阅频道
   */
  unsubscribe(channel: string) {
    this.subscribedChannels.delete(channel)
    this.send({ action: 'unsubscribe', channel })
  }
  
  /**
   * 添加消息处理器
   */
  onMessage(handler: MessageHandler) {
    this.messageHandlers.push(handler)
  }
  
  /**
   * 移除消息处理器
   */
  offMessage(handler: MessageHandler) {
    const index = this.messageHandlers.indexOf(handler)
    if (index > -1) {
      this.messageHandlers.splice(index, 1)
    }
  }
  
  /**
   * 获取连接状态
   */
  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }
  
  /**
   * 获取连接统计
   */
  async getStats(): Promise<any> {
    try {
      const res = await uni.request({
        url: `${this.baseUrl.replace('ws:', 'http:').replace('wss:', 'https:')}/api/push/stats`,
        method: 'GET'
      })
      return res.data
    } catch (e) {
      console.error('[Push] 获取统计失败:', e)
      return null
    }
  }
  
  /**
   * 断开连接
   */
  disconnect() {
    this.stopHeartbeat()
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
    this.messageHandlers = []
    this.subscribedChannels.clear()
  }
}

// 单例
export const pushService = new PushService()

// 默认导出
export default pushService

import request from './request'

/**
 * 获取用户通知列表
 */
export async function getNotifications(userId?: string, unreadOnly?: boolean) {
  const params: Record<string, string> = {}
  if (userId) params.user_id = userId
  if (unreadOnly) params.unread_only = 'true'
  
  const query = new URLSearchParams(params).toString()
  const url = `/api/notifications${query ? '?' + query : ''}`
  
  const res = await request<{ items: any[] }>({ url, method: 'GET' })
  return res?.items || []
}

/**
 * 获取未读通知数量
 */
export async function getUnreadCount(userId?: string) {
  const params = userId ? `?user_id=${userId}` : ''
  const res = await request<{ count: number }>({ url: `/api/notifications/unread-count${params}`, method: 'GET' })
  return res?.count || 0
}

/**
 * 标记通知为已读
 */
export async function markNotificationRead(notificationId: number) {
  const res = await uni.request({
    url: `/api/notifications/${notificationId}/read`,
    method: 'PUT'
  })
  return res.data
}

/**
 * 标记所有通知为已读
 */
export async function markAllRead(userId?: string) {
  const params = userId ? `?user_id=${userId}` : ''
  const res = await uni.request({
    url: `/api/notifications/read-all${params}`,
    method: 'PUT'
  })
  return res.data
}

/**
 * 删除单条通知
 */
export async function deleteNotification(notificationId: number) {
  const res = await uni.request({
    url: `/api/notifications/${notificationId}`,
    method: 'DELETE'
  })
  return res.data
}

/**
 * 清空所有通知
 */
export async function clearAllNotifications() {
  const res = await uni.request({
    url: `/api/notifications`,
    method: 'DELETE'
  })
  return res.data
}
