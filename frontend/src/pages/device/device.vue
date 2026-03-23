<template>
    <view class="container">
        <!-- 自定义导航栏 -->
        <view class="nav-bar" :style="{ paddingTop: statusBarHeight + 'px' }">
            <view class="nav-bar-content">
                <text class="nav-title">设备列表</text>
            </view>
        </view>

        <!-- 搜索栏 + 新增按钮 -->
        <view class="search-bar">
            <view class="search-input-wrap">
                <text class="search-icon">Q</text>
                <input class="search-input" type="text" v-model="searchKeyword" placeholder="搜索设备名称或编号"
                    @confirm="handleSearch" />
            </view>
            <view class="add-btn" @click="goToAdd">
                <text class="add-icon">+</text>
                <text class="add-text">新增</text>
            </view>
        </view>

        <!-- 筛选栏 -->
        <view class="filter-bar">
            <view class="filter-tags">
                <view :class="['filter-tag', statusIndex === 0 ? 'active' : '']" @click="selectStatus(0)">
                    <text>全部设备</text>
                </view>
                <view :class="['filter-tag', statusIndex === 1 ? 'active' : '']" @click="selectStatus(1)">
                    <text>正常</text>
                </view>
                <view :class="['filter-tag', statusIndex === 2 ? 'active' : '']" @click="selectStatus(2)">
                    <text>维护中</text>
                </view>
                <view :class="['filter-tag', statusIndex === 3 ? 'active' : '']" @click="selectStatus(3)">
                    <text>故障</text>
                </view>
                <view :class="['filter-tag', statusIndex === 4 ? 'active' : '']" @click="selectStatus(4)">
                    <text>停用</text>
                </view>
            </view>
            <picker class="sort-picker" mode="selector" :range="sortOptions" :value="sortIndex"
                @change="handleSortChange">
                <view class="sort-btn">
                    <text class="sort-text">{{ sortOptions[sortIndex] }}</text>
                    <text class="sort-arrow">v</text>
                </view>
            </picker>
        </view>

        <!-- 设备列表 -->
        <scroll-view class="device-list" scroll-y @scrolltolower="loadMore">
            <view class="swipe-wrapper" v-for="item in deviceList" :key="item.id">
                <view class="device-item"
                    :style="{ transform: `translateX(${item.id === swipedId ? -swipeOffset : 0}rpx)` }"
                    @touchstart="onTouchStart($event, item.id)" @touchmove="onTouchMove" @touchend="onTouchEnd">
                    <!-- 头部：名称、收藏和状态 -->
                    <view class="device-header">
                        <view class="device-title">
                            <text class="device-name">{{ item.name }}</text>
                            <view class="favorite-btn" @click.stop="toggleFavorite(item)">
                                <text :class="['favorite-icon', isFavorite(item.id) ? 'active' : '']">{{
                                    isFavorite(item.id) ? '★' : '☆' }}</text>
                            </view>
                        </view>
                        <view :class="['status-tag', `status-${item.status}`]">
                            <text class="status-dot"></text>
                            <text class="status-text">{{ formatStatus(item.status) }}</text>
                        </view>
                    </view>

                    <!-- 编号 -->
                    <text class="device-code">编号: {{ item.code }}</text>

                    <!-- 所属网点 -->
                    <view class="device-site">
                        <text class="site-icon">Q</text>
                        <text class="site-text">{{ item.site_name }}</text>
                    </view>

                    <!-- 底部：操作按钮 -->
                    <view class="device-footer">
                        <view class="device-info">
                            <text class="info-text">{{ item.type }}</text>
                            <text class="info-text">{{ item.location }}</text>
                        </view>
                        <view class="detail-btn" @click="goToDetail(item.id)">
                            <text class="detail-text">查看详情</text>
                            <text class="detail-arrow">›</text>
                        </view>
                    </view>
                </view>
                <!-- 左滑露出的操作按钮 -->
                <view class="swipe-actions" @click="showStatusPicker(item)">
                    <text class="swipe-action-text">标记状态</text>
                </view>
            </view>

            <!-- 加载状态 -->
            <view class="loading-more" v-if="loading">
                <text>加载中...</text>
            </view>
            <view class="no-more" v-if="!hasMore && deviceList.length > 0">
                <text>没有更多了</text>
            </view>
            <view class="empty" v-if="deviceList.length === 0 && !loading">
                <text>暂无设备数据</text>
            </view>
        </scroll-view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getDeviceList, updateDeviceStatus, type Device, type DeviceStatus } from '@/api/device'
import { addFavorite, removeFavorite } from '@/api/auth'
import { get } from '@/api/request'

// 数据
const deviceList = ref<Device[]>([])
const searchKeyword = ref('')
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const hasMore = ref(true)

// 状态栏高度
const statusBarHeight = ref(20)
const getStatusBarHeight = () => {
    const sysInfo = uni.getSystemInfoSync()
    statusBarHeight.value = sysInfo.statusBarHeight || 20
}

// 收藏列表
const favoriteDevices = ref<number[]>([])

// 状态筛选
const statusValues: (DeviceStatus | '')[] = ['', 'normal', 'maintenance', 'fault', 'disabled']
const statusIndex = ref(0)

// 排序选项
const sortOptions = ['按状态排序', '按名称排序', '按日期排序']
const sortIndex = ref(0)

// 格式化状态显示
const formatStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常',
        maintenance: '维护中',
        fault: '故障',
        disabled: '停用'
    }
    return statusMap[status] || status
}

// 判断是否已收藏
const isFavorite = (id: number) => {
    return favoriteDevices.value.includes(id)
}

// 切换收藏状态
const toggleFavorite = async (item: Device) => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        return
    }

    const index = favoriteDevices.value.indexOf(item.id)
    
    try {
        if (index > -1) {
            // 取消收藏 - 调用后端 API
            await removeFavorite(userInfo.id, 'device', item.id)
            favoriteDevices.value.splice(index, 1)
            uni.showToast({ title: '已取消收藏', icon: 'success' })
        } else {
            // 添加收藏 - 调用后端 API
            await addFavorite(userInfo.id, 'device', item.id)
            favoriteDevices.value.push(item.id)
            uni.showToast({ title: '已收藏', icon: 'success' })
        }
    } catch (error) {
        console.error('收藏操作失败:', error)
        uni.showToast({ title: '操作失败', icon: 'none' })
    }
}

// 加载收藏数据
const loadFavorites = async () => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) return

    try {
        const res = await get(`/api/favorites?user_id=${userInfo.id}`)
        if (res && res.devices) {
            favoriteDevices.value = res.devices.map((device: any) => device.id)
        }
    } catch (error) {
        console.error('加载收藏失败:', error)
        // 降级到本地存储
        const saved = uni.getStorageSync('favoriteDevices')
        if (saved && Array.isArray(saved)) {
            favoriteDevices.value = saved
        }
    }
}

// 左滑相关
const swipedId = ref<number | null>(null)
const swipeOffset = 180
const touchStartX = ref(0)
const touchStartY = ref(0)
const touchItemId = ref<number | null>(null)

const onTouchStart = (e: any, id: number) => {
    touchStartX.value = e.touches[0].clientX
    touchStartY.value = e.touches[0].clientY
    touchItemId.value = id
}

const onTouchMove = (e: any) => {
    const deltaX = e.touches[0].clientX - touchStartX.value
    const deltaY = e.touches[0].clientY - touchStartY.value
    // 水平滑动才触发
    if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > 30) {
        if (deltaX < 0) {
            swipedId.value = touchItemId.value
        } else {
            swipedId.value = null
        }
    }
}

const onTouchEnd = () => {
    // 保持当前状态
}

// 标记状态
const showStatusPicker = async (item: Device) => {
    uni.showActionSheet({
        itemList: ['正常', '维护中', '故障', '停用'],
        success: async (res) => {
            const statusList: DeviceStatus[] = ['normal', 'maintenance', 'fault', 'disabled']
            const statusLabels = ['正常', '维护中', '故障', '停用']
            const newStatus = statusList[res.tapIndex]
            if (newStatus !== item.status) {
                try {
                    await updateDeviceStatus(item.id, newStatus)
                    item.status = newStatus
                    uni.showToast({ title: `已标记为${statusLabels[res.tapIndex]}`, icon: 'none' })
                } catch (error) {
                    uni.showToast({ title: '更新失败', icon: 'none' })
                }
            }
            swipedId.value = null
        },
        fail: () => {
            swipedId.value = null
        }
    })
}

// 获取设备列表
const fetchDeviceList = async (isLoadMore = false) => {
    if (loading.value) return
    loading.value = true

    try {
        const params: any = {
            page: page.value,
            page_size: pageSize.value
        }

        if (searchKeyword.value) {
            params.keyword = searchKeyword.value
        }

        if (statusIndex.value > 0) {
            params.status = statusValues[statusIndex.value]
        }

        const res = await getDeviceList(params)

        if (isLoadMore) {
            deviceList.value = [...deviceList.value, ...res.items]
        } else {
            deviceList.value = res.items
        }

        hasMore.value = res.items.length === pageSize.value
    } catch (error) {
        console.error('获取设备列表失败:', error)
        uni.showToast({
            title: '获取数据失败',
            icon: 'none'
        })
    } finally {
        loading.value = false
    }
}

// 搜索
const handleSearch = () => {
    page.value = 1
    fetchDeviceList()
}

// 状态筛选
const selectStatus = (index: number) => {
    statusIndex.value = index
    page.value = 1
    fetchDeviceList()
}

// 排序变更
const handleSortChange = (e: any) => {
    sortIndex.value = e.detail.value
    page.value = 1
    fetchDeviceList()
}

// 加载更多
const loadMore = () => {
    if (!hasMore.value || loading.value) return
    page.value++
    fetchDeviceList(true)
}

// 跳转到详情
const goToDetail = (id: number) => {
    uni.navigateTo({
        url: `/pages/device/detail?id=${id}`
    })
}

// 跳转到添加
const goToAdd = () => {
    uni.navigateTo({
        url: '/pages/device/add'
    })
}

onMounted(() => {
    getStatusBarHeight()
    loadFavorites()
    fetchDeviceList()
    // 监听设备列表更新事件
    uni.$on('deviceListUpdate', () => {
        page.value = 1
        fetchDeviceList()
    })
})

onUnmounted(() => {
    // 页面卸载时移除事件监听
    uni.$off('deviceListUpdate')
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
}

.nav-bar {
    background: #ffffff;
}

.nav-bar-content {
    height: 88rpx;
    display: flex;
    align-items: center;
    justify-content: center;
}

.nav-title {
    font-size: 36rpx;
    font-weight: bold;
    color: #333;
}

.search-bar {
    display: flex;
    align-items: center;
    padding: 20rpx 30rpx;
    background-color: #fff;
    gap: 20rpx;
}

.search-input-wrap {
    flex: 1;
    display: flex;
    align-items: center;
    height: 72rpx;
    padding: 0 24rpx;
    background-color: #f5f5f5;
    border-radius: 36rpx;
}

.search-icon {
    font-size: 28rpx;
    color: #999;
    margin-right: 16rpx;
}

.search-input {
    flex: 1;
    font-size: 28rpx;
}

.add-btn {
    display: flex;
    align-items: center;
    padding: 0 24rpx;
    height: 72rpx;
    background-color: #165DFF;
    border-radius: 36rpx;
    gap: 8rpx;
    flex-shrink: 0;
}

.add-icon,
.add-text {
    color: #fff;
    font-size: 28rpx;
}

.filter-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20rpx 30rpx;
    background-color: #fff;
    border-top: 1rpx solid #f0f0f0;
}

.filter-tags {
    display: flex;
    gap: 16rpx;
}

.filter-tag {
    padding: 12rpx 24rpx;
    background-color: #f5f5f5;
    border-radius: 24rpx;
    font-size: 26rpx;
    color: #333;
}

.filter-tag.active {
    background-color: #165DFF;
    color: #fff;
}

.sort-btn {
    display: flex;
    align-items: center;
    gap: 8rpx;
}

.sort-text {
    font-size: 26rpx;
    color: #666;
}

.sort-arrow {
    font-size: 20rpx;
    color: #999;
}

.device-list {
    padding: 20rpx 30rpx;
    height: calc(100vh - 340rpx);
}

.swipe-wrapper {
    position: relative;
    overflow: hidden;
    border-radius: 16rpx;
    margin-bottom: 20rpx;
}

.device-item {
    background-color: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    position: relative;
    z-index: 2;
    transition: transform 0.2s ease;
}

.swipe-actions {
    position: absolute;
    right: 0;
    top: 0;
    bottom: 0;
    width: 180rpx;
    background-color: #165DFF;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1;
    border-radius: 0 16rpx 16rpx 0;
    padding-right: 20rpx;
}

.swipe-action-text {
    color: #fff;
    font-size: 28rpx;
}

.device-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16rpx;
}

.device-title {
    display: flex;
    align-items: center;
    gap: 16rpx;
}

.device-name {
    font-size: 34rpx;
    font-weight: bold;
    color: #333;
}

.favorite-btn {
    padding: 4rpx;
}

.favorite-icon {
    font-size: 36rpx;
    color: #ccc;
}

.favorite-icon.active {
    color: #faad14;
}

.status-tag {
    display: flex;
    align-items: center;
    padding: 6rpx 16rpx;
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

.status-maintenance {
    background-color: #fff7e6;
}

.status-maintenance .status-dot {
    background-color: #faad14;
}

.status-maintenance .status-text {
    color: #faad14;
}

.status-fault {
    background-color: #fff2f0;
}

.status-fault .status-dot {
    background-color: #ff4d4f;
}

.status-fault .status-text {
    color: #ff4d4f;
}

.status-disabled {
    background-color: #f5f5f5;
}

.status-disabled .status-dot {
    background-color: #999;
}

.status-disabled .status-text {
    color: #999;
}

.device-code {
    font-size: 26rpx;
    color: #999;
    margin-bottom: 12rpx;
    display: block;
}

.device-site {
    display: flex;
    align-items: center;
    margin-bottom: 20rpx;
}

.site-icon {
    font-size: 28rpx;
    color: #999;
    margin-right: 8rpx;
}

.site-text {
    font-size: 26rpx;
    color: #666;
}

.device-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 16rpx;
    padding-right: 10rpx;
    border-top: 1rpx solid #f0f0f0;
}

.device-info {
    display: flex;
    gap: 24rpx;
}

.info-text {
    font-size: 24rpx;
    color: #999;
}

.detail-btn {
    display: flex;
    align-items: center;
    gap: 4rpx;
}

.detail-text {
    font-size: 26rpx;
    color: #165DFF;
}

.detail-arrow {
    font-size: 24rpx;
    color: #165DFF;
}

.loading-more,
.no-more,
.empty {
    text-align: center;
    padding: 40rpx;
    color: #999;
    font-size: 28rpx;
}
</style>
