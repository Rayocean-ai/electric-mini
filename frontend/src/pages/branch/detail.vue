<template>
    <view class="container">
        <!-- 网点图片 -->
        <view class="site-image">
            <image v-if="site.image_url" :src="site.image_url" mode="aspectFill" />
            <view v-else class="image-placeholder">
                <text>{{ site.name || '' }}</text>
            </view>
            <view class="status-tag" :class="`status-${site.status}`">
                {{ formatStatus(site.status) }}
            </view>
        </view>

        <!-- 基本信息 -->
        <view class="info-section">
            <view class="section-title">基本信息</view>
            <view class="info-item">
                <text class="info-label">网点名称</text>
                <text class="info-value">{{ site.name }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">网点编号</text>
                <text class="info-value">{{ site.code }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">所属区域</text>
                <text class="info-value">{{ site.area }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">详细地址</text>
                <text class="info-value">{{ site.address }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">负责人</text>
                <text class="info-value">{{ site.manager }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">建成日期</text>
                <text class="info-value">{{ site.established_date }}</text>
            </view>
        </view>

        <!-- 设备统计 -->
        <view class="stats-section">
            <view class="section-title">设备统计</view>
            <view class="stats-grid">
                <view class="stat-item">
                    <text class="stat-value total">{{ site.total_devices }}</text>
                    <text class="stat-label">设备总数</text>
                </view>
                <view class="stat-item">
                    <text class="stat-value normal">{{ site.normal_devices }}</text>
                    <text class="stat-label">正常运行</text>
                </view>
                <view class="stat-item">
                    <text class="stat-value maintenance">{{ site.maintenance_devices }}</text>
                    <text class="stat-label">维护中</text>
                </view>
                <view class="stat-item">
                    <text class="stat-value fault">{{ site.fault_devices }}</text>
                    <text class="stat-label">故障</text>
                </view>
            </view>
        </view>

        <!-- 操作按钮 -->
        <view class="btn-section">
            <button class="btn-favorite" @click="toggleFavorite">
                <text class="favorite-icon">{{ isFavorite ? '★' : '☆' }}</text>
                <text>{{ isFavorite ? '已收藏' : '收藏' }}</text>
            </button>
            <button class="btn-edit" @click="handleEdit">编辑</button>
            <button class="btn-delete" @click="handleDelete">删除</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getSiteDetail, deleteSite, type Site } from '@/api/site'
import { addFavorite, removeFavorite } from '@/api/auth'

const site = ref<Partial<Site>>({})
const siteId = ref(0)
const isFavorite = ref(false)

const formatStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常',
        warning: '关注',
        error: '故障'
    }
    return statusMap[status] || status
}

const fetchSiteDetail = async () => {
    try {
        const res = await getSiteDetail(siteId.value)
        site.value = res
    } catch (error) {
        console.error('获取网点详情失败:', error)
        uni.showToast({ title: '获取详情失败', icon: 'none' })
    }
}

const handleEdit = () => {
    uni.navigateTo({
        url: `/pages/branch/edit?id=${siteId.value}`
    })
}

const handleDelete = () => {
    uni.showModal({
        title: '确认删除',
        content: `确定要删除网点"${site.value.name}"吗？删除后无法恢复。`,
        confirmColor: '#ff4d4f',
        success: async (res) => {
            if (res.confirm) {
                try {
                    await deleteSite(siteId.value)
                    uni.showToast({ title: '删除成功', icon: 'success' })
                    // 通知列表页刷新数据
                    uni.$emit('siteListUpdate')
                    setTimeout(() => {
                        uni.navigateBack()
                    }, 1500)
                } catch (error) {
                    console.error('删除网点失败:', error)
                }
            }
        }
    })
}

// 切换收藏状态
const toggleFavorite = async () => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        return
    }

    try {
        if (isFavorite.value) {
            // 取消收藏
            await removeFavorite(userInfo.id, 'site', siteId.value)
            isFavorite.value = false
            uni.showToast({ title: '已取消收藏', icon: 'success' })
        } else {
            // 添加收藏
            await addFavorite(userInfo.id, 'site', siteId.value)
            isFavorite.value = true
            uni.showToast({ title: '收藏成功', icon: 'success' })
        }
    } catch (error) {
        console.error('收藏操作失败:', error)
        uni.showToast({ title: '操作失败', icon: 'none' })
    }
}

// 检查是否已收藏
const checkFavoriteStatus = async () => {
    const userInfo = uni.getStorageSync('userInfo')
    if (!userInfo || !userInfo.id) return

    try {
        const res = await fetch(`/api/favorites?user_id=${userInfo.id}`)
        const data = await res.json()
        const isCollected = data.data.sites.some((site: any) => site.id === siteId.value)
        isFavorite.value = isCollected
    } catch (error) {
        console.error('获取收藏状态失败:', error)
    }
}

onMounted(() => {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]
    const options = (currentPage as any).options || {}
    siteId.value = parseInt(options.id) || 0

    if (siteId.value) {
        fetchSiteDetail()
        checkFavoriteStatus()
    }
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding-bottom: 40rpx;
}

.site-image {
    width: 100%;
    height: 400rpx;
    position: relative;
}

.site-image image {
    width: 100%;
    height: 100%;
}

.image-placeholder {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, #165DFF, #36CFC9);
    display: flex;
    align-items: center;
    justify-content: center;
}

.image-placeholder text {
    font-size: 80rpx;
    color: #fff;
    font-weight: bold;
}

.status-tag {
    position: absolute;
    top: 20rpx;
    right: 20rpx;
    padding: 8rpx 24rpx;
    border-radius: 8rpx;
    font-size: 24rpx;
}

.status-normal {
    background-color: rgba(82, 196, 26, 0.9);
    color: #fff;
}

.status-warning {
    background-color: rgba(250, 173, 20, 0.9);
    color: #fff;
}

.status-error {
    background-color: rgba(255, 77, 79, 0.9);
    color: #fff;
}

.info-section,
.stats-section {
    background-color: #fff;
    margin: 20rpx;
    border-radius: 16rpx;
    padding: 30rpx;
}

.section-title {
    font-size: 32rpx;
    font-weight: bold;
    color: #333;
    margin-bottom: 24rpx;
    padding-bottom: 16rpx;
    border-bottom: 1rpx solid #eee;
}

.info-item {
    display: flex;
    justify-content: space-between;
    padding: 16rpx 0;
}

.info-label {
    font-size: 28rpx;
    color: #999;
}

.info-value {
    font-size: 28rpx;
    color: #333;
    max-width: 400rpx;
    text-align: right;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20rpx;
}

.stat-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20rpx 0;
    background-color: #f9f9f9;
    border-radius: 12rpx;
}

.stat-value {
    font-size: 40rpx;
    font-weight: bold;
    margin-bottom: 8rpx;
}

.stat-value.total {
    color: #165DFF;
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

.stat-label {
    font-size: 22rpx;
    color: #999;
}

.btn-section {
    display: flex;
    gap: 20rpx;
    margin: 40rpx 20rpx;
}

.btn-favorite,
.btn-edit,
.btn-delete {
    flex: 1;
    height: 88rpx;
    line-height: 88rpx;
    border-radius: 44rpx;
    font-size: 32rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10rpx;
}

.btn-favorite {
    background-color: #fff;
    color: #faad14;
    border: 1rpx solid #faad14;
}

.btn-favorite .favorite-icon {
    font-size: 36rpx;
    font-weight: bold;
}

.btn-edit {
    background-color: #165DFF;
    color: #fff;
}

.btn-delete {
    background-color: #fff;
    color: #ff4d4f;
    border: 1rpx solid #ff4d4f;
}
</style>
