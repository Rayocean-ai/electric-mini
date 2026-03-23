<template>
    <view class="container">
        <view class="form-section">
            <view class="form-item">
                <text class="form-label">网点编号 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.code" placeholder="请输入网点编号" />
            </view>
            <view class="form-item">
                <text class="form-label">网点名称 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.name" placeholder="请输入网点名称" />
            </view>
            <view class="form-item">
                <text class="form-label">所属区域 <text class="required">*</text></text>
                <picker mode="selector" :range="areaOptions" :value="areaIndex" @change="handleAreaChange">
                    <view class="form-picker">
                        <text :class="formData.area ? '' : 'placeholder'">
                            {{ formData.area || '请选择区域' }}
                        </text>
                    </view>
                </picker>
            </view>
            <view class="form-item">
                <text class="form-label">详细地址 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.address" placeholder="请输入详细地址" />
            </view>
            <view class="form-item">
                <text class="form-label">负责人 <text class="required">*</text></text>
                <input class="form-input" type="text" v-model="formData.manager" placeholder="请输入负责人姓名" />
            </view>
            <view class="form-item">
                <text class="form-label">建成日期 <text class="required">*</text></text>
                <picker mode="date" :value="formData.established_date" @change="handleDateChange">
                    <view class="form-picker">
                        <text :class="formData.established_date ? '' : 'placeholder'">
                            {{ formData.established_date || '请选择日期' }}
                        </text>
                    </view>
                </picker>
            </view>
        </view>

        <view class="btn-section">
            <button class="btn-cancel" @click="handleCancel">取消</button>
            <button class="btn-submit" @click="handleSubmit" :loading="loading">保存</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getSiteDetail, updateSite, type SiteCreateParams } from '@/api/site'

const loading = ref(false)
const siteId = ref(0)

const formData = ref<SiteCreateParams>({
    code: '',
    name: '',
    area: '',
    address: '',
    manager: '',
    established_date: ''
})

const areaOptions = ['城南区', '城西区', '城北区', '城东区']
const areaIndex = ref(-1)

const fetchSiteDetail = async () => {
    try {
        const res = await getSiteDetail(siteId.value)
        formData.value = {
            code: res.code,
            name: res.name,
            area: res.area,
            address: res.address,
            manager: res.manager,
            established_date: res.established_date
        }
        areaIndex.value = areaOptions.indexOf(res.area)
    } catch (error) {
        console.error('获取网点详情失败:', error)
        uni.showToast({ title: '获取详情失败', icon: 'none' })
    }
}

const handleAreaChange = (e: any) => {
    areaIndex.value = e.detail.value
    formData.value.area = areaOptions[e.detail.value]
}

const handleDateChange = (e: any) => {
    formData.value.established_date = e.detail.value
}

const validateForm = () => {
    if (!formData.value.code) {
        uni.showToast({ title: '请输入网点编号', icon: 'none' })
        return false
    }
    if (!formData.value.name) {
        uni.showToast({ title: '请输入网点名称', icon: 'none' })
        return false
    }
    if (!formData.value.area) {
        uni.showToast({ title: '请选择所属区域', icon: 'none' })
        return false
    }
    if (!formData.value.address) {
        uni.showToast({ title: '请输入详细地址', icon: 'none' })
        return false
    }
    if (!formData.value.manager) {
        uni.showToast({ title: '请输入负责人', icon: 'none' })
        return false
    }
    if (!formData.value.established_date) {
        uni.showToast({ title: '请选择建成日期', icon: 'none' })
        return false
    }
    return true
}

const handleSubmit = async () => {
    if (!validateForm()) return
    
    loading.value = true
    try {
        await updateSite(siteId.value, formData.value)
        uni.showToast({ title: '保存成功', icon: 'success' })
        // 通知列表页刷新数据
        uni.$emit('siteListUpdate')
        setTimeout(() => {
            uni.navigateBack({ delta: 2 })
        }, 1500)
    } catch (error) {
        console.error('更新网点失败:', error)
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
    siteId.value = parseInt(options.id) || 0
    
    if (siteId.value) {
        fetchSiteDetail()
    }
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
