<template>
    <view class="container">
        <!-- 融合式导航 + 用户信息卡片 -->
        <view class="user-card" :style="{ paddingTop: statusBarHeight + 'px' }">
            <view class="user-card-content">
                <view class="user-avatar" @click="changeAvatar">
                    <image v-if="userInfo.avatar" :src="getAvatarUrl(userInfo.avatar)" mode="aspectFill" />
                    <text v-else class="avatar-text">{{ userInfo.name ? userInfo.name.substring(0, 1) : '?' }}</text>
                </view>
                <view class="user-info">
                    <text class="user-name">{{ userInfo.name || '未登录' }}</text>
                    <text class="user-role">{{ formatRole(userInfo.role) }}</text>
                </view>
            </view>
        </view>

        <!-- 功能菜单 -->
        <view class="menu-section">
            <view class="menu-item" @click="goToProfile">
                <view class="menu-left">
                    <view class="menu-icon" style="background-color: #e6f7ff;">
                        <text>👤</text>
                    </view>
                    <text class="menu-text">个人信息</text>
                </view>
                <view class="menu-right">
                    <text class="menu-arrow">›</text>
                </view>
            </view>

            <view class="menu-item" @click="goToFavorites">
                <view class="menu-left">
                    <view class="menu-icon" style="background-color: #fff7e6;">
                        <text>*</text>
                    </view>
                    <text class="menu-text">我的收藏</text>
                </view>
                <view class="menu-right">
                    <text class="menu-badge" v-if="favoriteCount > 0">{{ favoriteCount }}</text>
                    <text class="menu-arrow">›</text>
                </view>
            </view>

            <view class="menu-item" @click="goToNotifications">
                <view class="menu-left">
                    <view class="menu-icon" style="background-color: #fff2f0;">
                        <text>!</text>
                    </view>
                    <text class="menu-text">消息通知</text>
                </view>
                <view class="menu-right">
                    <text class="menu-badge unread" v-if="unreadCount > 0">{{ unreadCount }}</text>
                    <text class="menu-arrow">›</text>
                </view>
            </view>
        </view>

        <!-- 退出登录 -->
        <view class="logout-section">
            <view class="logout-btn" @click="handleLogout">
                <text class="logout-text">退出登录</text>
            </view>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { uploadAvatar, getUserInfo, getFavoritesCount } from '@/api/auth'
import { get } from '@/api/request'

interface UserInfo {
    id?: number
    name: string
    role: string
    avatar?: string
    phone?: string
    email?: string
    department?: string
}

const userInfo = ref<UserInfo>({
    name: '',
    role: ''
})

const favoriteCount = ref(0)
const unreadCount = ref(0)
const statusBarHeight = ref(20)

// 获取状态栏高度
const getStatusBarHeight = () => {
    const sysInfo = uni.getSystemInfoSync()
    statusBarHeight.value = sysInfo.statusBarHeight || 20
}

// 获取头像URL
const getAvatarUrl = (avatar: string) => {
    if (avatar.startsWith('http')) {
        return avatar
    }
    return `http://localhost:8088${avatar}`
}

// 修改头像
const changeAvatar = () => {
    uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: async (res) => {
            uni.showLoading({ title: '上传中...' })
            try {
                const result = await uploadAvatar(res.tempFilePaths[0])
                userInfo.value.avatar = result.avatar
                // 更新本地存储
                const storedInfo = uni.getStorageSync('userInfo') || {}
                const updatedInfo = { ...storedInfo, avatar: result.avatar }
                uni.setStorageSync('userInfo', updatedInfo)
                uni.hideLoading()
                uni.showToast({ title: '头像上传成功', icon: 'success' })
            } catch (error) {
                console.error('头像上传失败:', error)
                uni.hideLoading()
            }
        }
    })
}

// 格式化角色
const formatRole = (role: string) => {
    const roleMap: Record<string, string> = {
        admin: '管理员',
        engineer: '工程师',
        technician: '技术员',
        manager: '经理'
    }
    return roleMap[role] || role || '未知角色'
}

// 跳转到个人资料
const goToProfile = () => {
    uni.navigateTo({
        url: '/pages/profile/info'
    })
}

// 跳转到我的收藏
const goToFavorites = () => {
    uni.navigateTo({
        url: '/pages/profile/favorites'
    })
}

// 跳转到消息通知
const goToNotifications = () => {
    uni.navigateTo({
        url: '/pages/profile/notifications'
    })
}

// 退出登录
const handleLogout = () => {
    uni.showModal({
        title: '提示',
        content: '确定要退出登录吗？',
        success: (res) => {
            if (res.confirm) {
                uni.removeStorageSync('token')
                uni.removeStorageSync('userInfo')
                uni.reLaunch({
                    url: '/pages/login/login'
                })
            }
        }
    })
}

// 获取统计数据
const fetchCounts = async () => {
    const userInfoData = uni.getStorageSync('userInfo')
    if (userInfoData && userInfoData.id) {
        try {
            // 获取收藏数量
            const favRes = await getFavoritesCount(userInfoData.id)
            favoriteCount.value = favRes.count || 0
        } catch (e) {
            console.error('获取收藏数量失败:', e)
        }

        try {
            // 获取未读通知数量
            const notifRes = await get<{ count: number }>('/api/notifications/unread-count')
            unreadCount.value = notifRes.count || 0
        } catch (e) {
            console.error('获取未读通知数量失败:', e)
        }
    }
}

onMounted(() => {
    getStatusBarHeight()
    const info = uni.getStorageSync('userInfo')
    if (info) {
        userInfo.value = info
    }
    fetchCounts()
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
}

.user-card {
    background: linear-gradient(135deg, #165DFF, #36CFC9);
    margin-bottom: 20rpx;
}

.user-card-content {
    display: flex;
    align-items: center;
    padding: 40rpx 30rpx;
}

.user-avatar {
    width: 120rpx;
    height: 120rpx;
    background-color: rgba(255, 255, 255, 0.3);
    border-radius: 60rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 24rpx;
    overflow: hidden;
}

.user-avatar image {
    width: 100%;
    height: 100%;
}

.avatar-text {
    font-size: 48rpx;
    color: #fff;
    font-weight: bold;
}

.user-info {
    flex: 1;
    display: flex;
    flex-direction: column;
}

.user-name {
    font-size: 36rpx;
    font-weight: bold;
    color: #fff;
    margin-bottom: 8rpx;
}

.user-role {
    font-size: 26rpx;
    color: rgba(255, 255, 255, 0.8);
}

.user-arrow {
    font-size: 32rpx;
    color: rgba(255, 255, 255, 0.6);
}

.menu-section {
    background-color: #fff;
    border-radius: 16rpx;
    margin: 0 20rpx 20rpx;
    overflow: hidden;
}

.menu-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 30rpx;
    border-bottom: 1rpx solid #f5f5f5;
}

.menu-item:last-child {
    border-bottom: none;
}

.menu-left {
    display: flex;
    align-items: center;
}

.menu-icon {
    width: 72rpx;
    height: 72rpx;
    border-radius: 16rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 20rpx;
}

.menu-icon text {
    font-size: 36rpx;
}

.menu-text {
    font-size: 30rpx;
    color: #333;
}

.menu-right {
    display: flex;
    align-items: center;
    gap: 12rpx;
}

.menu-badge {
    min-width: 36rpx;
    height: 36rpx;
    line-height: 36rpx;
    padding: 0 12rpx;
    background-color: #f0f0f0;
    border-radius: 18rpx;
    font-size: 22rpx;
    color: #666;
    text-align: center;
}

.menu-badge.unread {
    background-color: #ff4d4f;
    color: #fff;
}

.menu-arrow {
    font-size: 28rpx;
    color: #ccc;
}

.logout-section {
    padding: 40rpx 20rpx;
}

.logout-btn {
    background-color: #fff;
    border-radius: 44rpx;
    padding: 24rpx 0;
    text-align: center;
}

.logout-text {
    font-size: 30rpx;
    color: #ff4d4f;
}
</style>
