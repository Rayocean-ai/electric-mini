/**
 * 人员管理 API
 */
import { get, post, put, del } from './request'

// 人员角色类型
export type UserRole = 'admin' | 'engineer' | 'technician' | 'manager'

// 人员状态
export type UserStatus = 'active' | 'inactive'

// 人员信息接口
export interface Personnel {
  id: number
  username: string
  name: string
  role: UserRole
  phone?: string
  email?: string
  department?: string
  sub_department?: string
  position?: string
  avatar?: string
  status: UserStatus
  created_at?: string
}

// 创建人员请求
export interface PersonnelCreate {
  username: string
  password: string
  name: string
  role: UserRole
  phone?: string
  email?: string
  department?: string
  sub_department?: string
  position?: string
}

// 更新人员请求
export interface PersonnelUpdate {
  name?: string
  role?: UserRole
  phone?: string
  email?: string
  department?: string
  sub_department?: string
  position?: string
  status?: UserStatus
}

// 分页响应
export interface PaginatedResponse<T> {
  total: number
  page: number
  page_size: number
  items: T[]
}

/**
 * 获取人员列表
 */
export const getPersonnelList = (params?: {
  page?: number
  page_size?: number
  keyword?: string
  role?: UserRole
  department?: string
  status?: UserStatus
}): Promise<PaginatedResponse<Personnel>> => {
  return get('/api/personnel', params)
}

/**
 * 获取人员详情
 */
export const getPersonnelDetail = (id: number): Promise<Personnel> => {
  return get(`/api/personnel/${id}`)
}

/**
 * 创建人员
 */
export const createPersonnel = (data: PersonnelCreate): Promise<Personnel> => {
  return post('/api/personnel', data)
}

/**
 * 更新人员
 */
export const updatePersonnel = (id: number, data: PersonnelUpdate): Promise<Personnel> => {
  return put(`/api/personnel/${id}`, data)
}

/**
 * 删除人员
 */
export const deletePersonnel = (id: number): Promise<void> => {
  return del(`/api/personnel/${id}`)
}
