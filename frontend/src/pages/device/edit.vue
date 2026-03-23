<template>
    <view class="container">
        <!-- 设备状态卡片 -->
        <view class="status-card">
            <view class="status-label">设备状态</view>
            <picker 
                mode="selector" 
                :range="statusOptions" 
                :value="statusIndex" 
                @change="handleStatusChange"
            >
                <view class="status-picker" :class="`status-${formData.status}`">
                    <text class="status-text">{{ formatStatus(formData.status) }}</text>
                    <text class="arrow">›</text>
                </view>
            </picker>
        </view>

        <view class="form-section">
            <view class="form-item">
                <text class="form-label">设备编号 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.code" placeholder="请输入设备编号" />
            </view>
            <view class="form-item">
                <text class="form-label">设备名称 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.name" placeholder="请输入设备名称" />
            </view>
            <view class="form-item">
                <text class="form-label">设备类型 <text class="required">*</text></text>
                <picker mode="selector" :range="typeOptions" :value="typeIndex" @change="handleTypeChange">
                    <view class="form-picker">
                        <text :class="formData.type ? '' : 'placeholder'">
                            {{ formData.type || '请选择设备类型' }}
                        </text>
                    </view>
                </picker>
            </view>
            <view class="form-item">
                <text class="form-label">所属网点 <text class="required">*</text></text>
                <picker mode="selector" :range="siteNames" :value="siteIndex" @change="handleSiteChange">
                    <view class="form-picker">
                        <text :class="formData.site_id ? '' : 'placeholder'">
                            {{ selectedSiteName || '请选择所属网点' }}
                        </text>
                    </view>
                </picker>
            </view>
            <view class="form-item">
                <text class="form-label">安装位置 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.location" placeholder="请输入安装位置" />
            </view>
            <view class="form-item">
                <text class="form-label">安装日期 <text class="required">*</text></text>
                <picker mode="date" :value="formData.install_date" @change="handleDateChange">
                    <view class="form-picker">
                        <text :class="formData.install_date ? '' : 'placeholder'">
                            {{ formData.install_date || '请选择日期' }}
                        </text>
                    </view>
                </picker>
            </view>
            <view class="form-item">
                <text class="form-label">生产厂商</text>
                <input class="form-input" type="text" v-model="formData.manufacturer" placeholder="请输入生产厂商" />
            </view>
            <view class="form-item">
                <text class="form-label">设备型号</text>
                <input class="form-input" type="text" v-model="formData.model" placeholder="请输入设备型号" />
            </view>
        </view>

        <view class="btn-section">
            <button class="btn-cancel" @click="handleCancel">取消</button>
            <button class="btn-submit" @click="handleSubmit" :loading="loading">保存</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getDeviceDetail, updateDevice, updateDeviceStatus, type DeviceCreateParams, type DeviceStatus } from '@/api/device'
import { getSiteList, type Site } from '@/api/site'

const loading = ref(false)
const deviceId = ref(0)
const sites = ref<Site[]>([])

const formData = ref<DeviceCreateParams & { status: DeviceStatus }>({
    code: '',
    name: '',
    type: '',
    site_id: 0,
    location: '',
    install_date: '',
    manufacturer: '',
    model: '',
    status: 'normal'
})

const typeOptions = ['变压器', '开关柜', '互感器', '电缆', '其他']
const typeIndex = ref(-1)
const siteIndex = ref(-1)

// 设备状态选项
const statusOptions = ['正常', '维护中', '故障', '停用']
const statusMap: Record<string, DeviceStatus> = {
    '正常': 'normal',
    '维护中': 'maintenance',
    '故障': 'fault',
    '停用': 'disabled'
}
const statusIndex = ref(-1)

const siteNames = computed(() => sites.value.map(s => s.name))
const selectedSiteName = computed(() => {
    const site = sites.value.find(s => s.id === formData.value.site_id)
    return site?.name || ''
})

const formatStatus = (status: DeviceStatus) => {
    const statusMap: Record<DeviceStatus, string> = {
        normal: '正常',
        maintenance: '维护中',
        fault: '故障',
        disabled: '停用'
    }
    return statusMap[status] || status
}

const fetchSites = async () => {
    try {
        const res = await getSiteList({ page_size: 100 })
        sites.value = res.items
    } catch (error) {
        console.error('获取网点列表失败:', error)
    }
}

const fetchDeviceDetail = async () => {
    try {
        const res = await getDeviceDetail(deviceId.value)
        formData.value = {
            code: res.code,
            name: res.name,
            type: res.type,
            site_id: res.site_id,
            location: res.location,
            install_date: res.install_date,
            manufacturer: res.manufacturer || '',
            model: res.model || '',
            status: res.status || 'normal'
        }
        typeIndex.value = typeOptions.indexOf(res.type)
        statusIndex.value = statusOptions.indexOf(formatStatus(res.status))

        // 等待 sites 加载后设置 siteIndex
        const checkSites = () => {
            if (sites.value.length > 0) {
                siteIndex.value = sites.value.findIndex(s => s.id === res.site_id)
            } else {
                setTimeout(checkSites, 100)
            }
        }
        checkSites()
    } catch (error) {
        console.error('获取设备详情失败:', error)
        uni.showToast({ title: '获取详情失败', icon: 'none' })
    }
}

const handleStatusChange = (e: any) => {
    statusIndex.value = e.detail.value
    const selectedStatus = statusOptions[e.detail.value]
    formData.value.status = statusMap[selectedStatus]
}

const handleTypeChange = (e: any) => {
    typeIndex.value = e.detail.value
    formData.value.type = typeOptions[e.detail.value]
}

const handleSiteChange = (e: any) => {
    siteIndex.value = e.detail.value
    formData.value.site_id = sites.value[e.detail.value].id
}

const handleDateChange = (e: any) => {
    formData.value.install_date = e.detail.value
}

const validateForm = () => {
    if (!formData.value.code) {
        uni.showToast({ title: '请输入设备编号', icon: 'none' })
        return false
    }
    if (!formData.value.name) {
        uni.showToast({ title: '请输入设备名称', icon: 'none' })
        return false
    }
    if (!formData.value.type) {
        uni.showToast({ title: '请选择设备类型', icon: 'none' })
        return false
    }
    if (!formData.value.site_id) {
        uni.showToast({ title: '请选择所属网点', icon: 'none' })
        return false
    }
    if (!formData.value.location) {
        uni.showToast({ title: '请输入安装位置', icon: 'none' })
        return false
    }
    if (!formData.value.install_date) {
        uni.showToast({ title: '请选择安装日期', icon: 'none' })
        return false
    }
    return true
}

const handleSubmit = async () => {
    if (!validateForm()) return

    loading.value = true
    try {
        // 直接提交所有字段（包括 status）
        await updateDevice(deviceId.value, formData.value)
        
        uni.showToast({ title: '保存成功', icon: 'success' })
        // 通知列表页刷新数据
        uni.$emit('deviceListUpdate')
        setTimeout(() => {
            uni.navigateBack({ delta: 2 })
        }, 1500)
    } catch (error) {
        console.error('更新设备失败:', error)
        uni.showToast({ title: '保存失败', icon: 'none' })
    } finally {
        loading.value = false
    }
}

const handleCancel = () => {
    uni.navigateBack()
}

onMounted(() => {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]
    const options = (currentPage as any).options || {}
    deviceId.value = parseInt(options.id) || 0

    fetchSites()
    if (deviceId.value) {
        fetchDeviceDetail()
    }
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding: 20rpx;
}

/* 状态卡片样式 */
.status-card {
    background-color: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.status-label {
    font-size: 28rpx;
    color: #333;
    font-weight: bold;
}

.status-picker {
    display: flex;
    align-items: center;
    padding: 12rpx 24rpx;
    border-radius: 8rpx;
    min-width: 200rpx;
    justify-content: space-between;
}

.status-picker.status-normal {
    background-color: rgba(82, 196, 26, 0.1);
}

.status-picker.status-maintenance {
    background-color: rgba(250, 173, 20, 0.1);
}

.status-picker.status-fault {
    background-color: rgba(255, 77, 79, 0.1);
}

.status-picker.status-disabled {
    background-color: rgba(153, 153, 153, 0.1);
}

.status-text {
    font-size: 28rpx;
    font-weight: bold;
}

.status-normal .status-text {
    color: #52c41a;
}

.status-maintenance .status-text {
    color: #faad14;
}

.status-fault .status-text {
    color: #ff4d4f;
}

.status-disabled .status-text {
    color: #999;
}

.arrow {
    font-size: 32rpx;
    color: #999;
    margin-left: 8rpx;
}

.form-section {
    background-color: #fff;
    border-radius: 16rpx;
    padding: 20rpx;
}

.form-item {
    padding: 24rpx 0;
    border-bottom: 1rpx solid #eee;
}

.form-item:last-child {
    border-bottom: none;
}

.form-label {
    display: block;
    font-size: 28rpx;
    color: #333;
    margin-bottom: 16rpx;
}

.required {
    color: #ff4d4f;
}

.form-input {
    width: 100%;
    height: 72rpx;
    padding: 0 24rpx;
    background-color: #f5f5f5;
    border-radius: 8rpx;
    font-size: 28rpx;
}

.form-picker {
    width: 100%;
    height: 72rpx;
    padding: 0 24rpx;
    background-color: #f5f5f5;
    border-radius: 8rpx;
    display: flex;
    align-items: center;
    font-size: 28rpx;
}

.placeholder {
    color: #999;
}

.btn-section {
    display: flex;
    gap: 20rpx;
    margin-top: 40rpx;
    padding: 0 20rpx;
}

.btn-cancel,
.btn-submit {
    flex: 1;
    height: 88rpx;
    line-height: 88rpx;
    border-radius: 44rpx;
    font-size: 32rpx;
}

.btn-cancel {
    background-color: #fff;
    color: #666;
    border: 1rpx solid #ddd;
}

.btn-submit {
    background-color: #165DFF;
    color: #fff;
}
</style>
