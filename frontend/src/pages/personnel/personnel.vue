<template>
    <view class="container">
        <!-- 搜索栏 -->
        <view class="search-bar">
            <input class="search-input" type="text" v-model="searchKeyword" placeholder="搜索姓名或用户名"
                @confirm="handleSearch" />
            <button class="search-btn" @click="handleSearch">搜索</button>
        </view>

        <!-- 筛选栏 -->
        <view class="filter-bar">
            <picker class="filter-item" mode="selector" :range="roleOptions" :value="roleIndex"
                @change="handleRoleChange">
                <text class="filter-text">{{ roleIndex > 0 ? roleOptions[roleIndex] : '全部角色' }}</text>
            </picker>
        </view>

        <!-- 人员列表 -->
        <scroll-view class="personnel-list" scroll-y @scrolltolower="loadMore">
            <view class="personnel-item" v-for="item in personnelList" :key="item.id" @click="goToEdit(item.id)">
                <view class="personnel-info">
                    <text class="personnel-name">{{ item.name }}</text>
                    <text class="personnel-role">{{ formatRole(item.role) }}</text>
                </view>
                <view class="personnel-dept">
                    <text class="dept-text">{{ item.department || '暂无部门' }}</text>
                    <text class="sub-dept-text" v-if="item.sub_department">{{ item.sub_department }}</text>
                    <text class="position-text">{{ item.position || '暂无职位' }}</text>
                </view>
                <view class="personnel-contact">
                    <text class="phone-text" v-if="item.phone">📞 {{ item.phone }}</text>
                    <text class="email-text" v-if="item.email">✉️ {{ item.email }}</text>
                </view>
                <view class="personnel-status">
                    <text :class="['status-badge', item.status === 'active' ? 'status-active' : 'status-inactive']">
                        {{ item.status === 'active' ? '在职' : '离职' }}
                    </text>
                </view>
            </view>

            <!-- 加载状态 -->
            <view class="loading-more" v-if="loading">
                <text>加载中...</text>
            </view>
            <view class="no-more" v-if="!hasMore && personnelList.length > 0">
                <text>没有更多了</text>
            </view>
            <view class="empty" v-if="personnelList.length === 0 && !loading">
                <text>暂无人员数据</text>
            </view>
        </scroll-view>

        <!-- 添加按钮 -->
        <view class="fab" @click="goToAdd">
            <text class="fab-icon">+</text>
        </view>
    </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getPersonnelList, type Personnel, type UserRole } from '@/api/personnel'

// 数据
const personnelList = ref<Personnel[]>([])
const searchKeyword = ref('')
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const hasMore = ref(true)

// 角色筛选
const roleOptions = ['全部角色', '管理员', '工程师', '技术员', '经理']
const roleValues: UserRole[] = ['admin', 'engineer', 'technician', 'manager']
const roleIndex = ref(0)

// 格式化角色显示
const formatRole = (role: string) => {
    const roleMap: Record<string, string> = {
        admin: '管理员',
        engineer: '工程师',
        technician: '技术员',
        manager: '经理'
    }
    return roleMap[role] || role
}

// 获取人员列表
const fetchPersonnelList = async (isLoadMore = false) => {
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

        if (roleIndex.value > 0) {
            params.role = roleValues[roleIndex.value - 1]
        }

        const res = await getPersonnelList(params)

        if (isLoadMore) {
            personnelList.value = [...personnelList.value, ...res.items]
        } else {
            personnelList.value = res.items
        }

        hasMore.value = res.items.length === pageSize.value
    } catch (error) {
        console.error('获取人员列表失败:', error)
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
    fetchPersonnelList()
}

// 角色筛选
const handleRoleChange = (e: any) => {
    roleIndex.value = e.detail.value
    page.value = 1
    fetchPersonnelList()
}

// 加载更多
const loadMore = () => {
    if (!hasMore.value || loading.value) return
    page.value++
    fetchPersonnelList(true)
}

// 跳转到编辑
const goToEdit = (id: number) => {
    uni.navigateTo({
        url: `/pages/personnel/edit?id=${id}`
    })
}

// 跳转到添加
const goToAdd = () => {
    uni.navigateTo({
        url: '/pages/personnel/add'
    })
}

onMounted(() => {
    fetchPersonnelList()
    // 监听人员更新事件
    uni.$on('personnelUpdated', () => {
        page.value = 1
        fetchPersonnelList()
    })
})

// 页面卸载时移除监听
onUnmounted(() => {
    uni.$off('personnelUpdated')
})
</script>

<style scoped>
.container {
    min-height: 100vh;
    background-color: #f5f5f5;
    padding-bottom: 40rpx;
}

.search-bar {
    display: flex;
    padding: 20rpx;
    background-color: #fff;
    gap: 20rpx;
}

.search-input {
    flex: 1;
    height: 72rpx;
    padding: 0 24rpx;
    background-color: #f5f5f5;
    border-radius: 36rpx;
    font-size: 28rpx;
}

.search-btn {
    width: 120rpx;
    height: 72rpx;
    line-height: 72rpx;
    background-color: #165DFF;
    color: #fff;
    font-size: 28rpx;
    border-radius: 36rpx;
    padding: 0;
}

.filter-bar {
    display: flex;
    padding: 20rpx;
    background-color: #fff;
    border-top: 1rpx solid #eee;
}

.filter-item {
    padding: 12rpx 24rpx;
    background-color: #f5f5f5;
    border-radius: 8rpx;
}

.filter-text {
    font-size: 28rpx;
    color: #333;
}

.personnel-list {
    padding: 20rpx;
}

.personnel-item {
    background-color: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
}

.personnel-info {
    display: flex;
    align-items: center;
    gap: 20rpx;
    margin-bottom: 16rpx;
}

.personnel-name {
    font-size: 32rpx;
    font-weight: bold;
    color: #333;
}

.personnel-role {
    font-size: 24rpx;
    color: #165DFF;
    background-color: #e6f0ff;
    padding: 4rpx 16rpx;
    border-radius: 8rpx;
}

.personnel-dept {
    display: flex;
    gap: 20rpx;
    margin-bottom: 12rpx;
}

.dept-text,
.sub-dept-text,
.position-text {
    font-size: 26rpx;
    color: #666;
}

.sub-dept-text {
    background-color: #f0f0f0;
    padding: 2rpx 12rpx;
    border-radius: 8rpx;
    font-size: 24rpx;
}

.personnel-contact {
    display: flex;
    flex-direction: column;
    gap: 8rpx;
}

.phone-text,
.email-text {
    font-size: 24rpx;
    color: #999;
}

.personnel-status {
    margin-top: 16rpx;
}

.status-badge {
    display: inline-block;
    padding: 4rpx 16rpx;
    border-radius: 8rpx;
    font-size: 24rpx;
}

.status-active {
    background-color: #e6f7e6;
    color: #52c41a;
}

.status-inactive {
    background-color: #fff2f0;
    color: #ff4d4f;
}

.loading-more,
.no-more,
.empty {
    text-align: center;
    padding: 40rpx;
    color: #999;
    font-size: 28rpx;
}

.fab {
    position: fixed;
    right: 40rpx;
    bottom: 100rpx;
    width: 100rpx;
    height: 100rpx;
    background-color: #165DFF;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4rpx 20rpx rgba(22, 93, 255, 0.4);
}

.fab-icon {
    color: #fff;
    font-size: 48rpx;
    font-weight: bold;
}
</style>
