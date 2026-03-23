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

    <!-- 登录表单 -->
    <view class="form-section">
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
        <text class="divider">|</text>
        <text class="link" @click="register">注册账号</text>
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
import { login } from '@/api/auth'

const loading = ref(false)

const form = reactive({
  username: 'admin',
  password: '123456'
})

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

// 忘记密码
const forgotPassword = () => {
  uni.showToast({ title: '功能开发中', icon: 'none' })
}

// 注册
const register = () => {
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
  padding-top: 100rpx;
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
