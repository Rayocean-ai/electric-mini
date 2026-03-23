<template>
    <view class="container">
        <!-- 选项卡 -->
        <view class="tab-bar">
            <view :class="['tab-item', activeTab === 'site' ? 'active' : '']" @click="activeTab = 'site'">
                <text>收藏网点</text>
                <text class="tab-count">({{ favoriteSites.length }})</text>
            </view>
            <view :class="['tab-item', activeTab === 'device' ? 'active' : '']" @click="activeTab = 'device'">
                <text>收藏设备</text>
                <text class="tab-count">({{ favoriteDevices.length }})</text>
            </view>
        </view>

        <!-- 收藏网点列表 -->
        <view class="list-section" v-if="activeTab === 'site'">
            <view class="list-item" v-for="item in favoriteSites" :key="item.id" @click="goToSiteDetail(item.id)">
                <view class="item-main">
                    <view class="item-header">
                        <text class="item-name">{{ item.name }}</text>
                        <view :class="['status-tag', `status-${item.status}`]">
                            <text class="status-dot"></text>
                            <text class="status-text">{{ formatSiteStatus(item.status) }}</text>
                        </view>
                    </view>
                    <text class="item-code">编号: {{ item.code }}</text>
                    <text class="item-address">{{ item.address }}</text>
                </view>
                <view class="item-action" @click.stop="removeFavorite('site', item.id)">
                    <text class="action-icon">*</text>
                </view>
            </view>
            <view class="empty" v-if="favoriteSites.length === 0">
                <text>暂无收藏的网点</text>
            </view>
        </view>

        <!-- 收藏设备列表 -->
        <view class="list-section" v-if="activeTab === 'device'">
            <view class="list-item" v-for="item in favoriteDevices" :key="item.id" @click="goToDeviceDetail(item.id)">
                <view class="item-main">
                    <view class="item-header">
                        <text class="item-name">{{ item.name }}</text>
                        <view :class="['status-tag', `status-${item.status}`]">
                            <text class="status-dot"></text>
                            <text class="status-text">{{ formatDeviceStatus(item.status) }}</text>
                        </view>
                    </view>
                    <text class="item-code">编号: {{ item.code }}</text>
                    <text class="item-address">{{ item.site_name }}</text>
                </view>
                <view class="item-action" @click.stop="removeFavorite('device', item.id)">
                    <text class="action-icon">*</text>
                </view>
            </view>
            <view class="empty" v-if="favoriteDevices.length === 0">
                <text>暂无收藏的设备</text>
            </view>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getFavorites, removeFavorite as removeFavoriteApi } from '@/api/auth'
import { get } from '@/api/request'

interface FavoriteSite {
    id: number
    name: string
    code: string
    address: string
    status: string
}

interface FavoriteDevice {
    id: number
    name: string
    code: string
    site_name: string
    status: string
}

const activeTab = ref<'site' | 'device'>('site')
const favoriteSites = ref<FavoriteSite[]>([])
const favoriteDevices = ref<FavoriteDevice[]>([])

// 格式化网点状态
const formatSiteStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常',
        warning: '关注',
        error: '故障'
    }
    return statusMap[status] || status
}

// 格式化设备状态
const formatDeviceStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常',
        maintenance: '维护中',
        fault: '故障',
        disabled: '停用'
    }
    return statusMap[status] || status
}

// 获取收藏数据
const fetchFavorites = async () => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        return
    }

    try {
        const res = await getFavorites(userInfo.id)
        favoriteSites.value = res.sites || []
        favoriteDevices.value = res.devices || []
    } catch (e) {
        console.error('获取收藏失败:', e)
        // 使用模拟数据作为后备
        favoriteSites.value = [
            { id: 1, name: '城南变电站', code: 'BDZ-2023-001', address: '城南区电力路88号', status: 'normal' },
            { id: 2, name: '城西配电房', code: 'PDF-2023-015', address: '城西区工业路12号', status: 'warning' }
        ]
        favoriteDevices.value = [
            { id: 1, name: '1号主变压器', code: 'BYQ-2018-001', site_name: '城南变电站', status: 'normal' }
        ]
    }
}

// 跳转到网点详情
const goToSiteDetail = (id: number) => {
    uni.navigateTo({
        url: `/pages/branch/detail?id=${id}`
    })
}

// 跳转到设备详情
const goToDeviceDetail = (id: number) => {
    uni.navigateTo({
        url: `/pages/device/detail?id=${id}`
    })
}

// 取消收藏
const removeFavorite = async (type: 'site' | 'device', id: number) => {
    uni.showModal({
        title: '提示',
        content: '确定要取消收藏吗？',
        success: async (res) => {
            if (res.confirm) {
                const userInfo = uni.getStorageSync('userInfo')
                if (!userInfo || !userInfo.id) return

                try {
                    await removeFavoriteApi(userInfo.id, type, id)
                    
                    // 更新本地列表
                    if (type === 'site') {
                        favoriteSites.value = favoriteSites.value.filter(item => item.id !== id)
                    } else {
                        favoriteDevices.value = favoriteDevices.value.filter(item => item.id !== id)
                    }
                    
                    uni.showToast({ title: '已取消收藏', icon: 'success' })
                } catch (e) {
                    console.error('取消收藏失败:', e)
                    uni.showToast({ title: '操作失败', icon: 'none' })
                }
            }
        }
    })
}

onMounted(() => {
    fetchFavorites()
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
}

.tab-bar {
    display: flex;
    background-color: #fff;
    padding: 0 30rpx;
    border-bottom: 1rpx solid #f0f0f0;
}

.tab-item {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 30rpx 0;
    font-size: 30rpx;
    color: #666;
    position: relative;
}

.tab-item.active {
    color: #165DFF;
}

.tab-item.active::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 80rpx;
    height: 4rpx;
    background-color: #165DFF;
    border-radius: 2rpx;
}

.tab-count {
    font-size: 24rpx;
    margin-left: 8rpx;
}

.list-section {
    padding: 20rpx;
}

.list-item {
    display: flex;
    align-items: center;
    background-color: #fff;
    border-radius: 16rpx;
    padding: 24rpx;
    margin-bottom: 16rpx;
}

.item-main {
    flex: 1;
}

.item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12rpx;
}

.item-name {
    font-size: 30rpx;
    font-weight: bold;
    color: #333;
}

.status-tag {
    display: flex;
    align-items: center;
    padding: 4rpx 12rpx;
    border-radius: 6rpx;
    gap: 6rpx;
}

.status-dot {
    width: 12rpx;
    height: 12rpx;
    border-radius: 50%;
}

.status-text {
    font-size: 22rpx;
}

.status-normal {
    background-color: #e6f7e6;
}

.status-normal .status-dot {
    background-color: #52c41a;
}

.status-normal .status-text {
    color: #52c41a;
}

.status-warning {
    background-color: #fff7e6;
}

.status-warning .status-dot {
    background-color: #faad14;
}

.status-warning .status-text {
    color: #faad14;
}

.status-error,
.status-fault {
    background-color: #fff2f0;
}

.status-error .status-dot,
.status-fault .status-dot {
    background-color: #ff4d4f;
}

.status-error .status-text,
.status-fault .status-text {
    color: #ff4d4f;
}

.status-maintenance {
    background-color: #fff7e6;
}

.status-maintenance .status-dot {
    background-color: #faad14;
}

.status-maintenance .status-text {
    color: #faad14;
}

.item-code,
.item-address {
    font-size: 26rpx;
    color: #999;
    display: block;
    margin-bottom: 8rpx;
}

.item-action {
    padding: 20rpx;
}

.action-icon {
    font-size: 40rpx;
    color: #faad14;
}

.empty {
    text-align: center;
    padding: 80rpx 0;
    color: #999;
    font-size: 28rpx;
}
</style>
