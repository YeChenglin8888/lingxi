<template>
  <view class="page">
    <!-- 未登录提示 -->
    <view class="login-required" v-if="!userStore.isLoggedIn">
      <text class="title">请先登录</text>
      <text class="desc">登录后可保存和管理档案</text>
      <button class="btn-primary" @tap="handleLogin">登录</button>
    </view>

    <!-- 档案列表 -->
    <view class="content" v-if="userStore.isLoggedIn">
      <!-- 标题 -->
      <view class="header">
        <text class="page-title">我的档案</text>
        <text class="count">共 {{ profileStore.profiles.length }} 个</text>
      </view>

      <!-- 加载状态 -->
      <view class="loading" v-if="profileStore.loading">
        <text>加载中...</text>
      </view>

      <!-- 空状态 -->
      <view class="empty" v-if="!profileStore.loading && profileStore.profiles.length === 0">
        <text class="empty-text">暂无档案</text>
        <button class="btn-primary" @tap="goCreate">创建档案</button>
      </view>

      <!-- 档案列表 -->
      <view class="profile-list" v-if="!profileStore.loading && profileStore.profiles.length > 0">
        <view
          class="profile-card"
          v-for="p in profileStore.profiles"
          :key="p.id"
          @tap="selectProfile(p)"
        >
          <view class="profile-header">
            <text class="profile-name">{{ p.name || '未命名' }}</text>
            <text class="profile-gender">{{ p.gender }}</text>
          </view>
          <view class="profile-body">
            <view class="info-row">
              <text class="label">出生日期</text>
              <text class="value">{{ formatDate(p) }}</text>
            </view>
            <view class="info-row">
              <text class="label">出生时间</text>
              <text class="value">{{ formatTime(p) }}</text>
            </view>
            <view class="info-row" v-if="p.birth_place">
              <text class="label">出生地点</text>
              <text class="value">{{ p.birth_place }}</text>
            </view>
            <view class="info-row" v-if="p.bazi_cache">
              <text class="label">八字</text>
              <text class="value bazi">{{ formatBazi(p.bazi_cache) }}</text>
            </view>
          </view>
          <view class="profile-footer">
            <button class="action-btn" @tap.stop="viewChart(p)">查看命盘</button>
            <button class="action-btn delete" @tap.stop="confirmDelete(p)">删除</button>
          </view>
        </view>
      </view>

      <!-- 创建档案按钮 -->
      <view class="create-btn" @tap="goCreate">
        <text class="plus">+</text>
        <text class="text">创建新档案</text>
      </view>
    </view>

    <!-- 删除确认弹窗 -->
    <view class="modal" v-if="showDeleteModal" @tap="showDeleteModal = false">
      <view class="modal-content" @tap.stop>
        <text class="modal-title">确认删除</text>
        <text class="modal-desc">删除后无法恢复，是否确认？</text>
        <view class="modal-buttons">
          <button class="btn-cancel" @tap="showDeleteModal = false">取消</button>
          <button class="btn-confirm" @tap="doDelete">确认删除</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../stores/user'
import { useProfileStore } from '../../stores/profile'
import type { Profile, BaziResult } from '../../api'

const userStore = useUserStore()
const profileStore = useProfileStore()

const showDeleteModal = ref(false)
const deletingProfile = ref<Profile | null>(null)

// 格式化日期
function formatDate(p: Profile): string {
  const calendarType = p.is_lunar ? '农历' : '公历'
  return `${p.birth_year}年${p.birth_month}月${p.birth_day}日 (${calendarType})`
}

// 格式化时间
function formatTime(p: Profile): string {
  const h = p.birth_hour.toString().padStart(2, '0')
  const m = p.birth_minute.toString().padStart(2, '0')
  return `${h}:${m}`
}

// 格式化八字
function formatBazi(bazi: BaziResult): string {
  const pillars = bazi.four_pillars
  return `${pillars.year.gan_zhi} ${pillars.month.gan_zhi} ${pillars.day.gan_zhi} ${pillars.hour.gan_zhi}`
}

// 登录
async function handleLogin() {
  try {
    await userStore.loginDev()
    uni.showToast({ title: '登录成功', icon: 'success' })
    await profileStore.loadProfiles()
  } catch (e) {
    uni.showToast({ title: '登录失败', icon: 'none' })
  }
}

// 选择档案
function selectProfile(p: Profile) {
  profileStore.selectProfile(p)
}

// 查看命盘
function viewChart(p: Profile) {
  profileStore.selectProfile(p)
  uni.navigateTo({ url: '/pages/chart/chart' })
}

// 创建档案
function goCreate() {
  uni.navigateTo({ url: '/pages/index/index' })
}

// 确认删除
function confirmDelete(p: Profile) {
  deletingProfile.value = p
  showDeleteModal.value = true
}

// 执行删除
async function doDelete() {
  if (!deletingProfile.value) return

  try {
    await profileStore.removeProfile(deletingProfile.value.id)
    showDeleteModal.value = false
    deletingProfile.value = null
    uni.showToast({ title: '删除成功', icon: 'success' })
  } catch (e) {
    uni.showToast({ title: '删除失败', icon: 'none' })
  }
}

onMounted(async () => {
  // 检查登录状态
  userStore.checkLogin()

  // 如果已登录，加载档案列表
  if (userStore.isLoggedIn) {
    await profileStore.loadProfiles()
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 30rpx;
}

/* 登录提示 */
.login-required {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 200rpx;
  text-align: center;
}

.login-required .title {
  font-size: 40rpx;
  color: #fff;
  font-weight: bold;
}

.login-required .desc {
  font-size: 28rpx;
  color: #999;
  margin-top: 20rpx;
}

.login-required .btn-primary {
  margin-top: 40rpx;
}

/* 头部 */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30rpx;
}

.page-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #fff;
}

.count {
  font-size: 24rpx;
  color: #999;
}

/* 加载状态 */
.loading {
  text-align: center;
  padding: 100rpx;
  color: #999;
}

/* 空状态 */
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx;
}

.empty-text {
  font-size: 28rpx;
  color: #999;
  margin-bottom: 30rpx;
}

/* 档案卡片 */
.profile-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.profile-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}

.profile-name {
  font-size: 32rpx;
  color: #fff;
  font-weight: bold;
}

.profile-gender {
  font-size: 24rpx;
  color: #C34A36;
  background: rgba(195, 74, 54, 0.2);
  padding: 6rpx 16rpx;
  border-radius: 10rpx;
}

.profile-body {
  padding: 10rpx 0;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 10rpx 0;
}

.info-row .label {
  font-size: 24rpx;
  color: #999;
}

.info-row .value {
  font-size: 24rpx;
  color: #fff;
}

.info-row .value.bazi {
  color: #C34A36;
  font-weight: bold;
}

.profile-footer {
  display: flex;
  gap: 16rpx;
  margin-top: 20rpx;
  padding-top: 20rpx;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.action-btn {
  flex: 1;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border-radius: 30rpx;
  padding: 16rpx;
  font-size: 26rpx;
  text-align: center;
}

.action-btn.delete {
  color: #C34A36;
  background: rgba(195, 74, 54, 0.1);
}

/* 创建按钮 */
.create-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  background: rgba(255, 255, 255, 0.05);
  border: 1px dashed rgba(255, 255, 255, 0.2);
  border-radius: 20rpx;
  padding: 40rpx;
  margin-top: 20rpx;
}

.create-btn .plus {
  font-size: 48rpx;
  color: #C34A36;
}

.create-btn .text {
  font-size: 28rpx;
  color: #999;
}

/* 弹窗 */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.modal-content {
  background: #1a1a1a;
  border-radius: 20rpx;
  padding: 40rpx;
  width: 80%;
  text-align: center;
}

.modal-title {
  font-size: 32rpx;
  color: #fff;
  font-weight: bold;
  display: block;
  margin-bottom: 20rpx;
}

.modal-desc {
  font-size: 28rpx;
  color: #999;
  display: block;
  margin-bottom: 40rpx;
}

.modal-buttons {
  display: flex;
  gap: 20rpx;
}

.btn-cancel {
  flex: 1;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border-radius: 30rpx;
  padding: 20rpx;
  font-size: 28rpx;
}

.btn-confirm {
  flex: 1;
  background: #C34A36;
  color: #fff;
  border-radius: 30rpx;
  padding: 20rpx;
  font-size: 28rpx;
}
</style>