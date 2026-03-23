/**
 * 设备管理 API
 */
import { get, post, put, del } from './request'

// 设备状态枚举
export type DeviceStatus = 'normal' | 'maintenance' | 'fault' | 'disabled'

// 设备信息
export interface Device {
  id: number
  code: string
  name: string
  type: string
  status: DeviceStatus
  site_id: number
  site_name: string
  location: string
  install_date: string
  manufacturer?: string
  image_url?: string
  model?: string
  voltage?: string
  frequency?: string
  phase?: string
  current_temp?: number
  current_voltage?: number
  current_current?: number
}

// 分页响应
export interface PaginatedDevices {
  total: number
  page: number
  page_size: number
  items: Device[]
}

// 查询参数
export interface DeviceQueryParams {
  page?: number
  page_size?: number
  keyword?: string
  site_id?: number
  status?: DeviceStatus
  device_type?: string
}

// 创建/更新设备参数
export interface DeviceCreateParams {
  code: string
  name: string
  type: string
  site_id: number
  location: string
  install_date: string
  manufacturer?: string
  model?: string
  status?: DeviceStatus
}

// 获取设备列表
export const getDeviceList = (params?: DeviceQueryParams) => {
  return get<PaginatedDevices>('/api/devices', params)
}

// 获取设备详情
export const getDeviceDetail = (id: number) => {
  return get<Device>(`/api/devices/${id}`)
}

// 创建设备
export const createDevice = (data: DeviceCreateParams) => {
  return post<Device>('/api/devices', data)
}

// 更新设备
export const updateDevice = (id: number, data: DeviceCreateParams) => {
  return put<Device>(`/api/devices/${id}`, data)
}

// 更新设备状态
export const updateDeviceStatus = (id: number, status: DeviceStatus) => {
  return patch<{ id: number; status: DeviceStatus }>(`/api/devices/${id}/status`, { status })
}

// 删除设备
export const deleteDevice = (id: number) => {
  return del(`/api/devices/${id}`)
}
