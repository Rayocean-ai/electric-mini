<template>
    <view class="container">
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
            <button class="btn-submit" @click="handleSubmit" :loading="loading">提交</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { createDevice, type DeviceCreateParams } from '@/api/device'
import { getSiteList, type Site } from '@/api/site'

const loading = ref(false)
const sites = ref<Site[]>([])

const formData = ref<DeviceCreateParams>({
    code: '',
    name: '',
    type: '',
    site_id: 0,
    location: '',
    install_date: '',
    manufacturer: '',
    model: ''
})

const typeOptions = ['变压器', '开关柜', '互感器', '电缆', '其他']
const typeIndex = ref(-1)
const siteIndex = ref(-1)

const siteNames = computed(() => sites.value.map(s => s.name))
const selectedSiteName = computed(() => {
    const site = sites.value.find(s => s.id === formData.value.site_id)
    return site?.name || ''
})

const fetchSites = async () => {
    try {
        const res = await getSiteList({ page_size: 100 })
        sites.value = res.items
    } catch (error) {
        console.error('获取网点列表失败:', error)
    }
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
        await createDevice(formData.value)
        uni.showToast({ title: '创建成功', icon: 'success' })
        // 通知列表页刷新数据
        uni.$emit('deviceListUpdate')
        setTimeout(() => {
            uni.navigateBack()
        }, 1500)
    } catch (error) {
        console.error('创建设备失败:', error)
    } finally {
        loading.value = false
    }
}

const handleCancel = () => {
    uni.navigateBack()
}

onMounted(() => {
    fetchSites()
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding: 20rpx;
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
