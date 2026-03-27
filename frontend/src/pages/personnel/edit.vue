<template>
    <view class="container">
        <!-- 基本信息 -->
        <view class="section">
            <text class="section-title">基本信息</text>
            <view class="form-item">
                <text class="label">用户名</text>
                <input class="input" v-model="form.username" disabled placeholder="用户名不可修改" />
            </view>
            <view class="form-item">
                <text class="label">姓名</text>
                <input class="input" v-model="form.name" placeholder="请输入姓名" />
            </view>
            <view class="form-item">
                <text class="label">角色</text>
                <picker mode="selector" :range="roleOptions" :value="roleIndex" @change="handleRoleChange">
                    <view class="picker">
                        <text>{{ form.role ? roleMap[form.role] : '请选择角色' }}</text>
                        <text class="arrow">›</text>
                    </view>
                </picker>
            </view>
            <view class="form-item">
                <text class="label">状态</text>
                <picker mode="selector" :range="statusOptions" :value="statusIndex" @change="handleStatusChange">
                    <view class="picker">
                        <text>{{ form.status === 'active' ? '在职' : '离职' }}</text>
                        <text class="arrow">›</text>
                    </view>
                </picker>
            </view>
        </view>

        <!-- 联系信息 -->
        <view class="section">
            <text class="section-title">联系信息</text>
            <view class="form-item">
                <text class="label">手机号</text>
                <input class="input" v-model="form.phone" placeholder="请输入手机号" />
            </view>
            <view class="form-item">
                <text class="label">邮箱</text>
                <input class="input" v-model="form.email" placeholder="请输入邮箱" />
            </view>
        </view>

        <!-- 工作信息 -->
        <view class="section">
            <text class="section-title">工作信息</text>
            <view class="form-item">
                <text class="label">部门</text>
                <input class="input" v-model="form.department" placeholder="请输入部门" />
            </view>
            <view class="form-item">
                <text class="label">二级部门</text>
                <input class="input" v-model="form.sub_department" placeholder="请输入二级部门" />
            </view>
            <view class="form-item">
                <text class="label">职位</text>
                <input class="input" v-model="form.position" placeholder="请输入职位" />
            </view>
        </view>

        <!-- 保存按钮 -->
        <view class="btn-section">
            <button class="btn-save" @click="handleSave">保存</button>
            <button class="btn-delete" @click="handleDelete">删除人员</button>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { getPersonnelDetail, updatePersonnel, deletePersonnel, type Personnel, type PersonnelUpdate } from '@/api/personnel'

const personnelId = ref(0)

// 表单数据
const form = ref<PersonnelUpdate & { username?: string }>({
    name: '',
    role: 'engineer',
    phone: '',
    email: '',
    department: '',
    position: '',
    status: 'active'
})

// 角色选项
const roleOptions = ['管理员', '工程师', '技术员', '经理']
const roleValues = ['admin', 'engineer', 'technician', 'manager']
const roleMap: Record<string, string> = {
    admin: '管理员',
    engineer: '工程师',
    technician: '技术员',
    manager: '经理'
}

// 状态选项
const statusOptions = ['在职', '离职']
const statusValues = ['active', 'inactive']

// 计算当前角色索引
const roleIndex = computed(() => {
    const index = roleValues.indexOf(form.value.role || 'engineer')
    return index >= 0 ? index : 1
})

// 计算当前状态索引
const statusIndex = computed(() => {
    return form.value.status === 'active' ? 0 : 1
})

// 处理角色选择
const handleRoleChange = (e: any) => {
    form.value.role = roleValues[e.detail.value] as Personnel['role']
}

// 处理状态选择
const handleStatusChange = (e: any) => {
    form.value.status = statusValues[e.detail.value] as Personnel['status']
}

// 加载人员详情
const loadPersonnelDetail = async () => {
    try {
        const res = await getPersonnelDetail(personnelId.value)
        form.value = {
            username: res.username,
            name: res.name,
            role: res.role,
            phone: res.phone || '',
            email: res.email || '',
            department: res.department || '',
            sub_department: res.sub_department || '',
            position: res.position || '',
            status: res.status
        }
    } catch (error) {
        console.error('获取人员详情失败:', error)
        uni.showToast({ title: '获取数据失败', icon: 'none' })
    }
}

// 保存
const handleSave = async () => {
    if (!form.value.name) {
        uni.showToast({ title: '请输入姓名', icon: 'none' })
        return
    }

    try {
        await updatePersonnel(personnelId.value, form.value)
        uni.showToast({ title: '保存成功', icon: 'success' })
        // 通知列表页面刷新
        uni.$emit('personnelUpdated')
        setTimeout(() => {
            uni.navigateBack()
        }, 1500)
    } catch (error) {
        console.error('保存失败:', error)
        uni.showToast({ title: '保存失败', icon: 'none' })
    }
}

// 删除人员
const handleDelete = () => {
    uni.showModal({
        title: '确认删除',
        content: `确定要删除人员 "${form.value.name || form.value.username}" 吗？此操作不可恢复。`,
        confirmColor: '#ff4d4f',
        success: async (res) => {
            if (res.confirm) {
                try {
                    await deletePersonnel(personnelId.value)
                    uni.showToast({ title: '删除成功', icon: 'success' })
                    // 通知列表页面刷新
                    uni.$emit('personnelUpdated')
                    setTimeout(() => {
                        uni.navigateBack()
                    }, 1500)
                } catch (error) {
                    console.error('删除失败:', error)
                    uni.showToast({ title: '删除失败', icon: 'none' })
                }
            }
        }
    })
}

onMounted(() => {
    const pages = getCurrentPages()
    const currentPage = pages[pages.length - 1]
    const id = currentPage.options?.id
    if (id) {
        personnelId.value = parseInt(id)
        loadPersonnelDetail()
    }
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding-bottom: 40rpx;
}

.section {
    background-color: #fff;
    margin-bottom: 20rpx;
    padding: 0 30rpx;
}

.section-title {
    display: block;
    font-size: 28rpx;
    color: #999;
    padding: 30rpx 0 20rpx;
    border-bottom: 1rpx solid #eee;
}

.form-item {
    display: flex;
    align-items: center;
    padding: 30rpx 0;
    border-bottom: 1rpx solid #eee;
}

.form-item:last-child {
    border-bottom: none;
}

.label {
    width: 160rpx;
    font-size: 30rpx;
    color: #333;
}

.input {
    flex: 1;
    font-size: 30rpx;
    color: #333;
}

.input:disabled {
    color: #999;
}

.picker {
    flex: 1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 30rpx;
    color: #333;
}

.arrow {
    color: #999;
    font-size: 36rpx;
}

.btn-section {
    padding: 40rpx 30rpx;
}

.btn-save {
    width: 100%;
    height: 88rpx;
    line-height: 88rpx;
    background-color: #165DFF;
    color: #fff;
    font-size: 32rpx;
    border-radius: 44rpx;
}

.btn-delete {
    width: 100%;
    height: 88rpx;
    line-height: 88rpx;
    background-color: #fff;
    color: #ff4d4f;
    font-size: 32rpx;
    border-radius: 44rpx;
    border: 2rpx solid #ff4d4f;
    margin-top: 30rpx;
}
</style>
