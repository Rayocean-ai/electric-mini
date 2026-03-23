<template>
    <view class="container">
        <!-- 设备图片 -->
        <view class="device-image">
            <image v-if="device.image_url" :src="device.image_url" mode="aspectFill" />
            <view v-else class="image-placeholder">
                <text>{{ device.name || '' }}</text>
            </view>
            <view class="status-tag" :class="`status-${device.status}`">
                {{ formatStatus(device.status) }}
            </view>
        </view>

        <!-- 基本信息 -->
        <view class="info-section">
            <view class="section-title">基本信息</view>
            <view class="info-item">
                <text class="info-label">设备名称</text>
                <text class="info-value">{{ device.name }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">设备编号</text>
                <text class="info-value">{{ device.code }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">设备类型</text>
                <text class="info-value">{{ device.type }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">所属网点</text>
                <text class="info-value">{{ device.site_name }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">安装位置</text>
                <text class="info-value">{{ device.location }}</text>
            </view>
            <view class="info-item">
                <text class="info-label">安装日期</text>
                <text class="info-value">{{ device.install_date }}</text>
            </view>
            <view class="info-item" v-if="device.manufacturer">
                <text class="info-label">生产厂商</text>
                <text class="info-value">{{ device.manufacturer }}</text>
            </view>
            <view class="info-item" v-if="device.model">
                <text class="info-label">设备型号</text>
                <text class="info-value">{{ device.model }}</text>
            </view>
        </view>

        <!-- 技术参数 -->
        <view class="info-section" v-if="device.voltage || device.frequency || device.phase">
            <view class="section-title">技术参数</view>
            <view class="info-item" v-if="device.voltage">
                <text class="info-label">额定电压</text>
                <text class="info-value">{{ device.voltage }}</text>
            </view>
            <view class="info-item" v-if="device.frequency">
                <text class="info-label">额定频率</text>
                <text class="info-value">{{ device.frequency }}</text>
            </view>
            <view class="info-item" v-if="device.phase">
                <text class="info-label">相数</text>
                <text class="info-value">{{ device.phase }}</text>
            </view>
        </view>

        <!-- 实时数据 -->
        <view class="info-section" v-if="device.current_temp || device.current_voltage || device.current_current">
            <view class="section-title">实时数据</view>
            <view class="realtime-grid">
                <view class="realtime-item" v-if="device.current_temp">
                    <text class="realtime-value">{{ device.current_temp }}°C</text>
                    <text class="realtime-label">温度</text>
                </view>
                <view class="realtime-item" v-if="device.current_voltage">
                    <text class="realtime-value">{{ device.current_voltage }}kV</text>
                    <text class="realtime-label">电压</text>
                </view>
                <view class="realtime-item" v-if="device.current_current">
                    <text class="realtime-value">{{ device.current_current }}A</text>
                    <text class="realtime-label">电流</text>
                </view>
            </view>
        </view>

        <!-- 操作按钮 -->
        <view class="btn-section">
            <button class="btn-edit" @click="handleEdit">编辑</button>
            <button class="btn-delete" @click="handleDelete">删除</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getDeviceDetail, deleteDevice, type Device } from '@/api/device'

const device = ref<Partial<Device>>({})
const deviceId = ref(0)

const formatStatus = (status: string) => {
    const statusMap: Record<string, string> = {
        normal: '正常',
        maintenance: '维护中',
        fault: '故障',
        disabled: '停用'
    }
    return statusMap[status] || status
}

const fetchDeviceDetail = async () => {
    try {
        const res = await getDeviceDetail(deviceId.value)
        device.value = res
    } catch (error) {
        console.error('获取设备详情失败:', error)
        uni.showToast({ title: '获取详情失败', icon: 'none' })
    }
}

const handleEdit = () => {
    uni.navigateTo({
        url: `/pages/device/edit?id=${deviceId.value}`
    })
}

const handleDelete = () => {
    uni.showModal({
        title: '确认删除',
        content: `确定要删除设备"${device.value.name}"吗？删除后无法恢复。`,
        confirmColor: '#ff4d4f',
        success: async (res) => {
            if (res.confirm) {
                try {
                    await deleteDevice(deviceId.value)
                    uni.showToast({ title: '删除成功', icon: 'success' })
                    // 通知列表页刷新数据
                    uni.$emit('deviceListUpdate')
                    setTimeout(() => {
                        uni.navigateBack()
                    }, 1500)
                } catch (error) {
                    console.error('删除设备失败:', error)
                }
            }
        }
    })
}

onMounted(() => {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]
    const options = (currentPage as any).options || {}
    deviceId.value = parseInt(options.id) || 0

    if (deviceId.value) {
        fetchDeviceDetail()
    }
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding-bottom: 40rpx;
}

.device-image {
    width: 100%;
    height: 400rpx;
    position: relative;
}

.device-image image {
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
    font-size: 60rpx;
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

.status-maintenance {
    background-color: rgba(250, 173, 20, 0.9);
    color: #fff;
}

.status-fault {
    background-color: rgba(255, 77, 79, 0.9);
    color: #fff;
}

.status-disabled {
    background-color: rgba(153, 153, 153, 0.9);
    color: #fff;
}

.info-section {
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

.realtime-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20rpx;
}

.realtime-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 24rpx;
    background-color: #f9f9f9;
    border-radius: 12rpx;
}

.realtime-value {
    font-size: 36rpx;
    font-weight: bold;
    color: #165DFF;
    margin-bottom: 8rpx;
}

.realtime-label {
    font-size: 24rpx;
    color: #999;
}

.btn-section {
    display: flex;
    gap: 20rpx;
    margin: 40rpx 20rpx;
}

.btn-edit,
.btn-delete {
    flex: 1;
    height: 88rpx;
    line-height: 88rpx;
    border-radius: 44rpx;
    font-size: 32rpx;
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
