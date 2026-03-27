/**
 * 认证相关 API
 */
import { post, get, del } from './request'

// 登录
export const login = (username: string, password: string) => {
  return post<{
    token: string
    user: {
      id: number
      username: string
      name: string
      role: string
      avatar: string | null
      phone: string | null
    }
  }>('/api/auth/login', { username, password })
}

// 手机号一键注册
export const registerByPhone = (phone: string) => {
  return post<{
    token: string
    user: {
      id: number
      username: string
      name: string
      role: string
      avatar: string | null
      phone: string | null
    }
    default_password: string
  }>('/api/auth/register-phone', { phone })
}

// 登出
export const logout = () => {
  return post('/api/auth/logout', {})
}

// 获取用户信息
export const getUserInfo = () => {
  return get<{
    id: number
    username: string
    name: string
    role: string
    avatar: string | null
  }>('/api/auth/user-info')
}

// 获取用户统计
export const getUserStats = () => {
  return get<{
    monthly_inspections: number
    completed_maintenance: number
    pending_tasks: number
  }>('/api/auth/user-stats')
}

// 上传头像
export const uploadAvatar = (filePath: string) => {
  return new Promise<{
    avatar: string
    user: {
      id: number
      username: string
      name: string
      role: string
      avatar: string
    }
  }>((resolve, reject) => {
    const token = uni.getStorageSync('token')
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) {
      uni.showToast({ title: '请先登录', icon: 'none' })
      reject(new Error('未登录'))
      return
    }
    
    uni.uploadFile({
      url: `http://localhost:8088/api/auth/upload-avatar?user_id=${userInfo.id}`,
      filePath: filePath,
      name: 'file',
      header: {
        'Authorization': `Bearer ${token}`
      },
      success: (res) => {
        const data = JSON.parse(res.data as string)
        if (data.code === 200) {
          resolve(data.data)
        } else {
          uni.showToast({ title: data.message || '上传失败', icon: 'none' })
          reject(data)
        }
      },
      fail: (err) => {
        uni.showToast({ title: '上传失败', icon: 'none' })
        reject(err)
      }
    })
  })
}

// 获取用户详细信息
export const getUserProfile = (userId: number) => {
  return get<{
    id: number
    username: string
    name: string
    role: string
    avatar: string | null
    phone: string | null
    email: string | null
    department: string | null
    position: string | null
  }>(`/api/user/profile?user_id=${userId}`)
}

// 更新用户信息
export const updateUserProfile = (userId: number, data: { name?: string; phone?: string; email?: string }) => {
  return post<{
    id: number
    username: string
    name: string
    role: string
    avatar: string | null
    phone: string | null
    email: string | null
    department: string | null
    position: string | null
  }>(`/api/user/profile?user_id=${userId}`, data)
}

// 修改密码
export const changePassword = (userId: number, oldPassword: string, newPassword: string) => {
  return post('/api/user/password', {
    old_password: oldPassword,
    new_password: newPassword
  })
}

// 获取用户收藏列表
export const getFavorites = (userId: number) => {
  return get<{
    sites: Array<{
      id: number
      name: string
      code: string
      address: string
      status: string
    }>
    devices: Array<{
      id: number
      name: string
      code: string
      site_name: string
      status: string
    }>
  }>(`/api/favorites?user_id=${userId}`)
}

// 获取收藏数量
export const getFavoritesCount = (userId: number) => {
  return get<{ count: number }>(`/api/favorites/count?user_id=${userId}`)
}

// 添加收藏
export const addFavorite = (userId: number, favoriteType: string, favoriteId: number) => {
  return post<{ id: number }>(`/api/favorites?user_id=${userId}`, {
    favorite_type: favoriteType,
    favorite_id: favoriteId
  })
}

// 取消收藏
export const removeFavorite = (userId: number, favoriteType: string, favoriteId: number) => {
  return del(`/api/favorites?user_id=${userId}&favorite_type=${favoriteType}&favorite_id=${favoriteId}`)
}
