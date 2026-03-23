/**
 * 仪表盘相关 API
 */
import { get } from './request'

// 获取仪表盘统计数据
export const getDashboardStats = () => {
  return get<{
    total_sites: number
    total_devices: number
    maintenance_devices: number
    fault_devices: number
    site_trend: number
    device_trend: number
    maintenance_trend: number
    fault_trend: number
    device_status_distribution: {
      normal: number
      maintenance: number
      fault: number
      disabled: number
    }
    recent_tasks: Array<{
      id: number
      title: string
      status: string
      manager: string
      deadline?: string
      complete_date?: string
    }>
  }>('/api/dashboard/stats')
}
