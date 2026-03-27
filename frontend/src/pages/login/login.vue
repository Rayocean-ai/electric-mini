<template>
  <view class="login-container">
    <!-- Logo区域 -->
    <view class="logo-section">
      <view class="logo-icon">
        <text class="icon">⚡</text>
      </view>
      <text class="app-title">信息系统数字化运维分析系统</text>
      <text class="app-subtitle">专业的信息系统管理解决方案</text>
    </view>

    <!-- 登录/注册切换标签 -->
    <view class="tab-section">
      <view class="tab-item" :class="{ active: mode === 'login' }" @click="switchMode('login')">
        <text class="tab-text">登录</text>
      </view>
      <view class="tab-item" :class="{ active: mode === 'register' }" @click="switchMode('register')">
        <text class="tab-text">手机号注册</text>
      </view>
    </view>

    <!-- 登录表单 -->
    <view class="form-section" v-if="mode === 'login'">
      <view class="input-group">
        <text class="input-label">用户名</text>
        <view class="input-wrapper">
          <text class="input-icon">👤</text>
          <input v-model="form.username" type="text" placeholder="请输入用户名" class="input" />
        </view>
      </view>

      <view class="input-group">
        <text class="input-label">密码</text>
        <view class="input-wrapper">
          <text class="input-icon">🔒</text>
          <input v-model="form.password" type="password" placeholder="请输入密码" class="input" />
        </view>
      </view>

      <button class="login-btn" :loading="loading" :disabled="loading" @click="handleLogin">
        {{ loading ? '登录中...' : '登录' }}
      </button>

      <view class="extra-links">
        <text class="link" @click="forgotPassword">忘记密码?</text>
      </view>
    </view>

    <!-- 注册表单 -->
    <view class="form-section" v-if="mode === 'register'">
      <view class="input-group">
        <text class="input-label">手机号</text>
        <view class="input-wrapper">
          <text class="input-icon">📱</text>
          <input v-model="registerForm.phone" type="number" maxlength="11" placeholder="请输入手机号" class="input" />
        </view>
      </view>

      <view class="tips-text">
        <text class="tips">注册后默认密码为手机号后6位</text>
      </view>

      <button class="login-btn" :loading="loading" :disabled="loading" @click="handleRegister">
        {{ loading ? '注册中...' : '一键注册' }}
      </button>

      <view class="extra-links">
        <text class="link" @click="switchMode('login')">已有账号？去登录</text>
      </view>
    </view>

    <!-- 底部公司信息 -->
    <view class="footer">
      <text class="company">内蒙古锐洋智能科技有限公司</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { login, registerByPhone } from '@/api/auth'

const loading = ref(false)
const mode = ref<'login' | 'register'>('login')

const form = reactive({
  username: 'admin',
  password: '123456'
})

const registerForm = reactive({
  phone: ''
})

// 切换登录/注册模式
const switchMode = (newMode: 'login' | 'register') => {
  mode.value = newMode
}

// 验证手机号格式
const validatePhone = (phone: string): boolean => {
  const phoneRegex = /^1[3-9]\d{9}$/
  return phoneRegex.test(phone)
}

// 登录处理
const handleLogin = async () => {
  if (!form.username.trim()) {
    uni.showToast({ title: '请输入用户名', icon: 'none' })
    return
  }
  if (!form.password.trim()) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const res = await login(form.username, form.password)

    // 保存登录信息
    uni.setStorageSync('token', res.token)
    uni.setStorageSync('userInfo', res.user)

    uni.showToast({
      title: '登录成功',
      icon: 'success'
    })

    // 跳转到首页
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 1500)
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}

// 注册处理
const handleRegister = async () => {
  const phone = registerForm.phone.trim()

  if (!phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }

  if (!validatePhone(phone)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const res = await registerByPhone(phone)
    console.log('注册接口返回数据:', JSON.stringify(res, null, 2))

    // 保存登录信息
    uni.setStorageSync('token', res.token)
    uni.setStorageSync('userInfo', res.user)

    uni.showToast({
      title: `注册成功，默认密码：${res.default_password}`,
      icon: 'none',
      duration: 3000
    })

    // 跳转到首页
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 2000)
  } catch (error: any) {
    console.error('注册失败:', error)
    const errorMsg = error?.message || '注册失败，请稍后重试'
    uni.showToast({ title: errorMsg, icon: 'none' })
  } finally {
    loading.value = false
  }
}

// 忘记密码
const forgotPassword = () => {
  uni.showToast({ title: '功能开发中', icon: 'none' })
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  padding: 40rpx;
}

.logo-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 60rpx;
}

.tab-section {
  display: flex;
  justify-content: center;
  margin-bottom: 30rpx;
  padding: 0 40rpx;
}

.tab-item {
  flex: 1;
  text-align: center;
  padding: 24rpx 0;
  position: relative;
}

.tab-item.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 60rpx;
  height: 4rpx;
  background: #165DFF;
  border-radius: 2rpx;
}

.tab-text {
  font-size: 32rpx;
  color: #999;
}

.tab-item.active .tab-text {
  color: #165DFF;
  font-weight: bold;
}

.logo-icon {
  width: 160rpx;
  height: 160rpx;
  background: #e6f0ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 40rpx;
}

.icon {
  font-size: 80rpx;
}

.app-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333;
  text-align: center;
  margin-bottom: 16rpx;
}

.app-subtitle {
  font-size: 26rpx;
  color: #999;
}

.form-section {
  background: #f8f8f8;
  border-radius: 24rpx;
  padding: 60rpx 40rpx;
  margin-bottom: 40rpx;
}

.input-group {
  margin-bottom: 40rpx;
}

.input-label {
  font-size: 28rpx;
  color: #333;
  margin-bottom: 16rpx;
  display: block;
}

.input-wrapper {
  display: flex;
  align-items: center;
  background: #f5f5f5;
  border-radius: 12rpx;
  padding: 0 24rpx;
  height: 96rpx;
}

.input-icon {
  font-size: 36rpx;
  margin-right: 20rpx;
}

.input {
  flex: 1;
  font-size: 30rpx;
  color: #333;
}

.tips-text {
  margin-bottom: 30rpx;
}

.tips {
  font-size: 24rpx;
  color: #999;
}

.login-btn {
  background: #165DFF;
  color: #ffffff;
  font-size: 32rpx;
  font-weight: bold;
  height: 96rpx;
  line-height: 96rpx;
  border-radius: 12rpx;
  margin-top: 20rpx;
}

.login-btn:active {
  opacity: 0.8;
}

.extra-links {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 40rpx;
}

.link {
  font-size: 28rpx;
  color: #165DFF;
}

.divider {
  font-size: 28rpx;
  color: #999;
  margin: 0 20rpx;
}

.footer {
  padding: 40rpx 0;
  text-align: center;
}

.company {
  font-size: 24rpx;
  color: #999;
}
</style>
