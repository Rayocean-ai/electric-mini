<script setup lang="ts">
import { onLaunch, onShow, onHide } from "@dcloudio/uni-app";
import { initPush, disconnectPush } from "@/stores/push";

onLaunch(() => {
  console.log("App Launch");
  
  // 初始化推送服务
  // 从本地存储获取用户 ID
  const userInfo = uni.getStorageSync('userInfo')
  if (userInfo) {
    const user = typeof userInfo === 'string' ? JSON.parse(userInfo) : userInfo
    if (user?.id) {
      initPush(String(user.id))
      console.log('[App] 推送服务已初始化')
    }
  }
});

onShow(() => {
  console.log("App Show");
  // 恢复连接（如果断开了）
});

onHide(() => {
  console.log("App Hide");
  // 保持连接，不需要断开
});
</script>
<style></style>
