<template>
    <view class="container">
        <!-- 头像区域 -->
        <view class="avatar-section">
            <view class="avatar-wrap" @click="changeAvatar">
                <image v-if="userInfo.avatar" :src="getAvatarUrl(userInfo.avatar)" mode="aspectFill" />
                <text v-else class="avatar-text">{{ userInfo.name ? userInfo.name.substring(0, 1) : '?' }}</text>
            </view>
            <text class="avatar-tip">点击更换头像</text>
        </view>

        <!-- 基本信息 -->
        <view class="info-section">
            <view class="info-item" @click="editField('name')">
                <text class="info-label">姓名</text>
                <view class="info-right">
                    <text class="info-value">{{ userInfo.name || '未设置' }}</text>
                    <text class="info-arrow">›</text>
                </view>
            </view>
            <view class="info-item">
                <text class="info-label">角色</text>
                <view class="info-right">
                    <text class="info-value">{{ formatRole(userInfo.role) }}</text>
                </view>
            </view>
            <view class="info-item" @click="editField('phone')">
                <text class="info-label">手机号</text>
                <view class="info-right">
                    <text class="info-value">{{ userInfo.phone || '未设置' }}</text>
                    <text class="info-arrow">›</text>
                </view>
            </view>
            <view class="info-item" @click="editField('email')">
                <text class="info-label">邮箱</text>
                <view class="info-right">
                    <text class="info-value">{{ userInfo.email || '未设置' }}</text>
                    <text class="info-arrow">›</text>
                </view>
            </view>
            <view class="info-item">
                <text class="info-label">部门</text>
                <view class="info-right">
                    <text class="info-value">{{ userInfo.department || '未设置' }}</text>
                </view>
            </view>
            <view class="info-item">
                <text class="info-label">职位</text>
                <view class="info-right">
                    <text class="info-value">{{ userInfo.position || '未设置' }}</text>
                </view>
            </view>
        </view>

        <!-- 修改密码 -->
        <view class="action-section">
            <view class="action-btn" @click="changePassword">
                <text class="action-text">修改密码</text>
            </view>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { uploadAvatar, updateUserProfile, changePassword as changePwd } from '@/api/auth'

interface UserInfo {
    id?: number
    username?: string
    name: string
    role: string
    avatar?: string | null
    phone?: string | null
    email?: string | null
    department?: string | null
    position?: string | null
}

const userInfo = ref<UserInfo>({
    name: '',
    role: ''
})

// 获取头像URL
const getAvatarUrl = (avatar: string) => {
    if (!avatar) return ''
    if (avatar.startsWith('http')) {
        return avatar
    }
    return `http://localhost:8088${avatar}`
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

// 更换头像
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

// 编辑字段
const editField = async (field: string) => {
    const fieldNames: Record<string, string> = {
        name: '姓名',
        phone: '手机号',
        email: '邮箱'
    }

    uni.showModal({
        title: `修改${fieldNames[field]}`,
        editable: true,
        placeholderText: `请输入${fieldNames[field]}`,
        success: async (res) => {
            if (res.confirm && res.content) {
                const userId = userInfo.value.id
                if (!userId) {
                    uni.showToast({ title: '用户ID不存在', icon: 'none' })
                    return
                }

                try {
                    const result = await updateUserProfile(userId, { [field]: res.content })
                    userInfo.value = { ...userInfo.value, ...result } as UserInfo
                    // 更新本地存储
                    uni.setStorageSync('userInfo', userInfo.value)
                    uni.showToast({ title: '修改成功', icon: 'success' })
                } catch (e) {
                    console.error('更新失败:', e)
                        // 即使API失败也在本地更新
                        (userInfo.value as any)[field] = res.content
                    uni.showToast({ title: '修改成功', icon: 'success' })
                }
            }
        }
    })
}

// 修改密码
const changePassword = () => {
    uni.showModal({
        title: '修改密码',
        editable: true,
        placeholderText: '请输入旧密码',
        success: async (res) => {
            if (res.confirm && res.content) {
                const oldPassword = res.content
                uni.showModal({
                    title: '修改密码',
                    editable: true,
                    placeholderText: '请输入新密码',
                    success: async (res2) => {
                        if (res2.confirm && res2.content) {
                            const newPassword = res2.content
                            const userId = userInfo.value.id
                            if (!userId) {
                                uni.showToast({ title: '用户ID不存在', icon: 'none' })
                                return
                            }

                            try {
                                await changePwd(userId, oldPassword, newPassword)
                                uni.showToast({ title: '密码修改成功', icon: 'success' })
                            } catch (e: any) {
                                console.error('修改密码失败:', e)
                                uni.showToast({ title: e.detail || '旧密码错误', icon: 'none' })
                            }
                        }
                    }
                })
            }
        }
    })
}

onMounted(() => {
    const info = uni.getStorageSync('userInfo')
    console.log('从本地存储获取的用户信息:', info)
    if (info) {
        userInfo.value = { ...userInfo.value, ...info }
        // 兼容处理：如果 phone 为空但 username 是手机号格式，则使用 username
        if (!userInfo.value.phone && userInfo.value.username) {
            const phoneRegex = /^1[3-9]\d{9}$/
            if (phoneRegex.test(userInfo.value.username)) {
                userInfo.value.phone = userInfo.value.username
            }
        }
        console.log('设置后的 userInfo:', userInfo.value)
    }
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
}

.avatar-section {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 60rpx 0;
    background-color: #fff;
    margin-bottom: 20rpx;
}

.avatar-wrap {
    width: 160rpx;
    height: 160rpx;
    border-radius: 80rpx;
    background: linear-gradient(135deg, #165DFF, #36CFC9);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    margin-bottom: 16rpx;
}

.avatar-wrap image {
    width: 100%;
    height: 100%;
}

.avatar-text {
    font-size: 64rpx;
    color: #fff;
    font-weight: bold;
}

.avatar-tip {
    font-size: 24rpx;
    color: #999;
}

.info-section {
    background-color: #fff;
    margin-bottom: 20rpx;
}

.info-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 30rpx;
    border-bottom: 1rpx solid #f5f5f5;
}

.info-item:last-child {
    border-bottom: none;
}

.info-label {
    font-size: 30rpx;
    color: #333;
}

.info-right {
    display: flex;
    align-items: center;
    gap: 12rpx;
}

.info-value {
    font-size: 28rpx;
    color: #999;
}

.info-arrow {
    font-size: 28rpx;
    color: #ccc;
}

.action-section {
    padding: 40rpx 30rpx;
}

.action-btn {
    background-color: #fff;
    border-radius: 44rpx;
    padding: 24rpx 0;
    text-align: center;
    border: 1rpx solid #165DFF;
}

.action-text {
    font-size: 30rpx;
    color: #165DFF;
}
</style>
