<template>
    <view class="container">
        <!-- 自定义导航栏 -->
        <view class="nav-bar" :style="{ paddingTop: statusBarHeight + 'px' }">
            <view class="nav-bar-content">
                <text class="nav-title">网点列表</text>
            </view>
        </view>

        <!-- 搜索栏 + 新增按钮 -->
        <view class="search-bar">
            <view class="search-input-wrap">
                <text class="search-icon">Q</text>
                <input class="search-input" type="text" v-model="searchKeyword" placeholder="搜索网点名称或编号"
                    @confirm="handleSearch" />
            </view>
            <view class="add-btn" @click="goToAdd">
                <text class="add-icon">+</text>
                <text class="add-text">新增</text>
            </view>
        </view>

        <!-- 网点列表 -->
        <scroll-view class="site-list" scroll-y @scrolltolower="loadMore">
            <view class="site-item" v-for="item in siteList" :key="item.id">
                <!-- 头部：名称、收藏和状态 -->
                <view class="site-header">
                    <view class="site-title">
                        <text class="site-name">{{ item.name }}</text>
                        <view class="favorite-btn" @click.stop="toggleFavorite(item)">
                            <text :class="['favorite-icon', isFavorite(item.id) ? 'active' : '']">{{ isFavorite(item.id)
                                ? '★' : '☆' }}</text>
                        </view>
                    </view>
                    <view :class="['status-tag', `status-${item.status}`]">
                        <text class="status-dot"></text>
                        <text class="status-text">{{ formatStatus(item.status) }}</text>
                    </view>
                </view>

                <!-- 编号 -->
                <text class="site-code">编号: {{ item.code }}</text>

                <!-- 地址 -->
                <view class="site-address">
                    <text class="address-icon">Q</text>
                    <text class="address-text">{{ item.address }}</text>
                </view>

                <!-- 底部：统计和操作 -->
                <view class="site-footer">
                    <view class="site-stats">
                        <view class="stat-item">
                            <text class="stat-label">设备总数</text>
                            <text class="stat-value">{{ item.total_devices }}</text>
                        </view>
                        <view class="stat-item">
                            <text class="stat-label">运行中</text>
                            <text class="stat-value normal">{{ item.normal_devices }}</text>
                        </view>
                        <view class="stat-item">
                            <text class="stat-label">{{ item.fault_devices > 0 ? '故障' : '维护中' }}</text>
                            <text :class="['stat-value', item.fault_devices > 0 ? 'fault' : 'maintenance']">
                                {{ item.fault_devices > 0 ? item.fault_devices : item.maintenance_devices }}
                            </text>
                        </view>
                    </view>
                    <view class="detail-btn" @click="goToDetail(item.id)">
                        <text class="detail-text">查看详情</text>
                        <text class="detail-arrow">›</text>
                    </view>
                </view>
            </view>

            <!-- 加载状态 -->
            <view class="loading-more" v-if="loading">
                <text>加载中...</text>
            </view>
            <view class="no-more" v-if="!hasMore && siteList.length > 0">
                <text>没有更多了</text>
            </view>
            <view class="empty" v-if="siteList.length === 0 && !loading">
                <text>暂无网点数据</text>
            </view>
        </scroll-view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getSiteList, type Site, type SiteStatus } from '@/api/site'
import { addFavorite, removeFavorite } from '@/api/auth'
import { get } from '@/api/request'

// 数据
const siteList = ref<Site[]>([])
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
const favoriteSites = ref<number[]>([])

// 格式化状态显示
const formatStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常运行',
        warning: '需关注',
        error: '有故障'
    }
    return statusMap[status] || status
}

// 判断是否已收藏
const isFavorite = (id: number) => {
    return favoriteSites.value.includes(id)
}

// 切换收藏状态
const toggleFavorite = async (item: Site) => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        return
    }

    const index = favoriteSites.value.indexOf(item.id)
    
    try {
        if (index > -1) {
            // 取消收藏 - 调用后端 API
            await removeFavorite(userInfo.id, 'site', item.id)
            favoriteSites.value.splice(index, 1)
            uni.showToast({ title: '已取消收藏', icon: 'success' })
        } else {
            // 添加收藏 - 调用后端 API
            await addFavorite(userInfo.id, 'site', item.id)
            favoriteSites.value.push(item.id)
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
        if (res && res.sites) {
            favoriteSites.value = res.sites.map((site: any) => site.id)
        }
    } catch (error) {
        console.error('加载收藏失败:', error)
        // 降级到本地存储
        const saved = uni.getStorageSync('favoriteSites')
        if (saved && Array.isArray(saved)) {
            favoriteSites.value = saved
        }
    }
}

// 获取网点列表
const fetchSiteList = async (isLoadMore = false) => {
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

        const res = await getSiteList(params)

        if (isLoadMore) {
            siteList.value = [...siteList.value, ...res.items]
        } else {
            siteList.value = res.items
        }

        hasMore.value = res.items.length === pageSize.value
    } catch (error) {
        console.error('获取网点列表失败:', error)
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
    fetchSiteList()
}

// 加载更多
const loadMore = () => {
    if (!hasMore.value || loading.value) return
    page.value++
    fetchSiteList(true)
}

// 跳转到详情
const goToDetail = (id: number) => {
    uni.navigateTo({
        url: `/pages/branch/detail?id=${id}`
    })
}

// 跳转到添加
const goToAdd = () => {
    uni.navigateTo({
        url: '/pages/branch/add'
    })
}

onMounted(() => {
    getStatusBarHeight()
    loadFavorites()
    fetchSiteList()
    // 监听网点列表更新事件
    uni.$on('siteListUpdate', () => {
        page.value = 1
        fetchSiteList()
    })
})

onUnmounted(() => {
    // 页面卸载时移除事件监听
    uni.$off('siteListUpdate')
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
    border: 1rpx solid #eee;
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

.site-list {
    padding: 20rpx 30rpx;
    height: calc(100vh - 200rpx);
}

.site-item {
    background-color: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
}

.site-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16rpx;
}

.site-title {
    display: flex;
    align-items: center;
    gap: 16rpx;
}

.site-name {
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
    padding: 8rpx 20rpx;
    border-radius: 8rpx;
    gap: 8rpx;
}

.status-dot {
    width: 16rpx;
    height: 16rpx;
    border-radius: 50%;
}

.status-text {
    font-size: 24rpx;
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

.status-error {
    background-color: #fff2f0;
}

.status-error .status-dot {
    background-color: #ff4d4f;
}

.status-error .status-text {
    color: #ff4d4f;
}

.site-code {
    font-size: 26rpx;
    color: #999;
    margin-bottom: 12rpx;
    display: block;
}

.site-address {
    display: flex;
    align-items: center;
    margin-bottom: 24rpx;
}

.address-icon {
    font-size: 28rpx;
    color: #999;
    margin-right: 8rpx;
}

.address-text {
    font-size: 26rpx;
    color: #666;
}

.site-footer {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-right: 10rpx;
}

.site-stats {
    display: flex;
    gap: 40rpx;
}

.stat-item {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
}

.stat-label {
    font-size: 24rpx;
    color: #999;
    margin-bottom: 8rpx;
}

.stat-value {
    font-size: 36rpx;
    font-weight: bold;
    color: #333;
}

.stat-value.normal {
    color: #52c41a;
}

.stat-value.maintenance {
    color: #faad14;
}

.stat-value.fault {
    color: #ff4d4f;
}

.detail-btn {
    display: flex;
    align-items: center;
    gap: 4rpx;
}

.detail-text {
    font-size: 28rpx;
    color: #165DFF;
}

.detail-arrow {
    font-size: 28rpx;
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
