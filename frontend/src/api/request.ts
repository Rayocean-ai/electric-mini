/**
 * API 请求封装
 * 后端地址: http://localhost:8889
 */

// API 基础地址 - 开发环境使用本地后端
const BASE_URL = 'http://localhost:8889'

// 请求拦截
type RequestMethod = 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH' | 'OPTIONS' | 'HEAD' | 'TRACE' | 'CONNECT'

const request = <T>(options: UniApp.RequestOptions & { method?: RequestMethod }): Promise<T> => {
  return new Promise((resolve, reject) => {
    // 获取 token
    const token = uni.getStorageSync('token')
    
    uni.request({
      ...options,
      url: `${BASE_URL}${options.url}`,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
        ...options.header
      },
      success: (res) => {
        const data = res.data as any
        if (res.statusCode >= 200 && res.statusCode < 300) {
          if (data.code === 200) {
            resolve(data.data)
          } else {
            uni.showToast({
              title: data.message || '请求失败',
              icon: 'none'
            })
            reject(data)
          }
        } else if (res.statusCode === 401) {
          uni.showToast({
            title: '登录已过期，请重新登录',
            icon: 'none'
          })
          // 清除登录状态并跳转到登录页
          uni.removeStorageSync('token')
          uni.removeStorageSync('userInfo')
          uni.reLaunch({ url: '/pages/login/login' })
          reject(data)
        } else {
          uni.showToast({
            title: data.detail || '网络错误',
            icon: 'none'
          })
          reject(data)
        }
      },
      fail: (err) => {
        uni.showToast({
          title: '网络请求失败',
          icon: 'none'
        })
        reject(err)
      }
    })
  })
}

// GET 请求
export const get = <T>(url: string, params?: any): Promise<T> => {
  return request<T>({
    url,
    method: 'GET',
    data: params
  })
}

// POST 请求
export const post = <T>(url: string, data?: any): Promise<T> => {
  return request<T>({
    url,
    method: 'POST',
    data
  })
}

// PUT 请求
export const put = <T>(url: string, data?: any): Promise<T> => {
  return request<T>({
    url,
    method: 'PUT',
    data
  })
}

// PATCH 请求
export const patch = <T>(url: string, data?: any): Promise<T> => {
  return request<T>({
    url,
    method: 'PATCH' as any,
    data
  })
}

// DELETE 请求
export const del = <T>(url: string, params?: any): Promise<T> => {
  return request<T>({
    url,
    method: 'DELETE',
    data: params
  })
}

export default request
