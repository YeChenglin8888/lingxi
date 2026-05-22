<script setup lang="ts">
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'
import { useUserStore } from './stores/user'

onLaunch(() => {
  console.log('App Launch')
  // 检查登录状态
  const userStore = useUserStore()
  userStore.checkLogin()
})

onShow(() => {
  console.log('App Show')
})

onHide(() => {
  console.log('App Hide')
})
</script>

<style>
/* 全局样式 */
page {
  background-color: #121212;
  color: #ffffff;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  min-height: 100vh;
}

/* 新中式赛博风格配色 */
:root {
  --color-primary: #C34A36;     /* 朱砂红 */
  --color-secondary: #2A5CAA;   /* 景泰蓝 */
  --color-accent: #D4AF37;      /* 暗金色 */
  --color-bg-dark: #121212;     /* 玄色背景 */
  --color-bg-light: #F7F4ED;    /* 宣纸白 */
  --color-text: #ffffff;
  --color-text-secondary: #999999;

  /* 五行颜色 */
  --color-wood: #4A7C59;
  --color-fire: #C34A36;
  --color-earth: #B8860B;
  --color-metal: #C0C0C0;
  --color-water: #1A1A2E;
}

/* 通用样式 */
.container {
  padding: 30rpx;
}

.card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.btn-primary {
  background: linear-gradient(135deg, #C34A36, #E85A46);
  color: #ffffff;
  border-radius: 50rpx;
  padding: 24rpx 48rpx;
  font-size: 32rpx;
  border: none;
  text-align: center;
}

.btn-primary:active {
  opacity: 0.8;
}

.input-field {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
  color: #ffffff;
  font-size: 30rpx;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.input-field::placeholder {
  color: #666666;
}

/* 加载动画 */
.loading-spinner {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40rpx;
}
</style>
