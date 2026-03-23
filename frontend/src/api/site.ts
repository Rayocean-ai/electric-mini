/**
 * 网点管理 API
 */
import { get, post, put, del } from './request'

// 网点状态枚举
export type SiteStatus = 'normal' | 'warning' | 'error'

// 网点信息
export interface Site {
  id: number
  code: string
  name: string
  area: string
  address: string
  status: SiteStatus
  total_devices: number
  normal_devices: number
  maintenance_devices: number
  fault_devices: number
  manager: string
  established_date: string
  image_url?: string
}

// 分页响应
export interface PaginatedSites {
  total: number
  page: number
  page_size: number
  items: Site[]
}

// 查询参数
export interface SiteQueryParams {
  page?: number
  page_size?: number
  keyword?: string
  area?: string
  status?: SiteStatus
}

// 创建/更新网点参数
export interface SiteCreateParams {
  code: string
  name: string
  area: string
  address: string
  manager: string
  established_date: string
}

// 获取网点列表
export const getSiteList = (params?: SiteQueryParams) => {
  return get<PaginatedSites>('/api/sites', params)
}

// 获取网点详情
export const getSiteDetail = (id: number) => {
  return get<Site>(`/api/sites/${id}`)
}

// 创建网点
export const createSite = (data: SiteCreateParams) => {
  return post<Site>('/api/sites', data)
}

// 更新网点
export const updateSite = (id: number, data: SiteCreateParams) => {
  return put<Site>(`/api/sites/${id}`, data)
}

// 删除网点
export const deleteSite = (id: number) => {
  return del(`/api/sites/${id}`)
}
