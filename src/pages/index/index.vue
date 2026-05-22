<template>
  <view class="page">
    <!-- 背景装饰 -->
    <view class="bg-decoration">
      <view class="star star-1"></view>
      <view class="star star-2"></view>
      <view class="star star-3"></view>
    </view>

    <!-- 标题 -->
    <view class="header">
      <text class="title">灵犀古籍 AI</text>
      <text class="subtitle">探索命理 溯源古籍</text>
    </view>

    <!-- 输入表单 -->
    <view class="form-card">
      <!-- 称呼 -->
      <view class="form-item">
        <text class="label">称呼</text>
        <input
          class="input-field"
          v-model="form.name"
          placeholder="请输入称呼（选填）"
          placeholder-class="placeholder"
        />
      </view>

      <!-- 性别 -->
      <view class="form-item">
        <text class="label">性别</text>
        <view class="gender-picker">
          <view
            class="gender-option"
            :class="{ active: form.gender === '男' }"
            @tap="form.gender = '男'"
          >
            <text>男</text>
          </view>
          <view
            class="gender-option"
            :class="{ active: form.gender === '女' }"
            @tap="form.gender = '女'"
          >
            <text>女</text>
          </view>
        </view>
      </view>

      <!-- 日历类型 -->
      <view class="form-item">
        <text class="label">日历类型</text>
        <view class="calendar-switch">
          <view
            class="switch-option"
            :class="{ active: !form.isLunar }"
            @tap="form.isLunar = false"
          >
            <text>公历</text>
          </view>
          <view
            class="switch-option"
            :class="{ active: form.isLunar }"
            @tap="form.isLunar = true"
          >
            <text>农历</text>
          </view>
        </view>
      </view>

      <!-- 出生日期 -->
      <view class="form-item">
        <text class="label">出生日期</text>
        <picker
          mode="date"
          :value="dateStr"
          @change="onDateChange"
        >
          <view class="picker-value">
            <text>{{ dateStr || '请选择日期' }}</text>
            <text class="arrow">›</text>
          </view>
        </picker>
      </view>

      <!-- 出生时间 -->
      <view class="form-item">
        <text class="label">出生时间</text>
        <picker
          mode="time"
          :value="timeStr"
          @change="onTimeChange"
        >
          <view class="picker-value">
            <text>{{ timeStr || '请选择时间' }}</text>
            <text class="arrow">›</text>
          </view>
        </picker>
      </view>

      <!-- 出生地点 -->
      <view class="form-item">
        <text class="label">出生地点</text>
        <view class="location-picker" @tap="showLocationPicker = true">
          <text v-if="form.birthPlace">{{ form.birthPlace }}</text>
          <text v-else class="placeholder">请选择出生地点</text>
          <text class="arrow">›</text>
        </view>
      </view>

      <!-- 经纬度（高级选项） -->
      <view class="form-item advanced" v-if="showAdvanced">
        <text class="label">经度</text>
        <input
          class="input-field small"
          v-model="form.longitude"
          placeholder="如: 116.4074"
          type="digit"
        />
      </view>
      <view class="form-item advanced" v-if="showAdvanced">
        <text class="label">纬度</text>
        <input
          class="input-field small"
          v-model="form.latitude"
          placeholder="如: 39.9042"
          type="digit"
        />
      </view>

      <!-- 高级选项开关 -->
      <view class="advanced-toggle" @tap="showAdvanced = !showAdvanced">
        <text>{{ showAdvanced ? '收起高级选项' : '展开高级选项' }}</text>
      </view>
    </view>

    <!-- 提交按钮 -->
    <button class="btn-primary submit-btn" @tap="handleSubmit" :loading="submitting">
      <text v-if="!submitting">推 演</text>
      <text v-else>推演中...</text>
    </button>

    <!-- 登录提示 -->
    <view class="login-tip" v-if="!userStore.isLoggedIn">
      <text @tap="handleDevLogin">点击登录以保存档案</text>
    </view>

    <!-- 地点选择弹窗 -->
    <view class="modal" v-if="showLocationPicker" @tap="showLocationPicker = false">
      <view class="modal-content" @tap.stop>
        <view class="modal-header">
          <text class="modal-title">选择城市</text>
          <text class="modal-close" @tap="showLocationPicker = false">×</text>
        </view>
        <view class="city-list">
          <view
            class="city-item"
            v-for="city in cities"
            :key="city.name"
            @tap="selectCity(city)"
          >
            <text>{{ city.name }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../../stores/user'
import { useProfileStore } from '../../stores/profile'
import { calculateBazi } from '../../api'

const userStore = useUserStore()
const profileStore = useProfileStore()

// 表单数据
const form = ref({
  name: '',
  gender: '男',
  isLunar: false,
  year: 1990,
  month: 1,
  day: 1,
  hour: 12,
  minute: 0,
  birthPlace: '',
  longitude: '116.4074',
  latitude: '39.9042'
})

const dateStr = computed({
  get: () => `${form.value.year}-${String(form.value.month).padStart(2, '0')}-${String(form.value.day).padStart(2, '0')}`,
  set: (val: string) => {
    const [y, m, d] = val.split('-').map(Number)
    form.value.year = y
    form.value.month = m
    form.value.day = d
  }
})

const timeStr = computed({
  get: () => `${String(form.value.hour).padStart(2, '0')}:${String(form.value.minute).padStart(2, '0')}`,
  set: (val: string) => {
    const [h, m] = val.split(':').map(Number)
    form.value.hour = h
    form.value.minute = m
  }
})

const showAdvanced = ref(false)
const showLocationPicker = ref(false)
const submitting = ref(false)

// 城市列表
const cities = [
  { name: '北京市', longitude: 116.4074, latitude: 39.9042 },
  { name: '上海市', longitude: 121.4737, latitude: 31.2304 },
  { name: '广州市', longitude: 113.2644, latitude: 23.1291 },
  { name: '深圳市', longitude: 114.0579, latitude: 22.5431 },
  { name: '杭州市', longitude: 120.1551, latitude: 30.2741 },
  { name: '成都市', longitude: 104.0665, latitude: 30.5723 },
  { name: '武汉市', longitude: 114.3054, latitude: 30.5931 },
  { name: '南京市', longitude: 118.7969, latitude: 32.0603 },
  { name: '西安市', longitude: 108.9402, latitude: 34.3416 },
  { name: '重庆市', longitude: 106.5516, latitude: 29.5630 }
]

function onDateChange(e: any) {
  dateStr.value = e.detail.value
}

function onTimeChange(e: any) {
  timeStr.value = e.detail.value
}

function selectCity(city: typeof cities[0]) {
  form.value.birthPlace = city.name
  form.value.longitude = String(city.longitude)
  form.value.latitude = String(city.latitude)
  showLocationPicker.value = false
}

// 开发环境登录
async function handleDevLogin() {
  try {
    await userStore.loginDev()
    uni.showToast({ title: '登录成功', icon: 'success' })
  } catch (e) {
    console.error('登录失败', e)
  }
}

// 提交排盘
async function handleSubmit() {
  if (!form.value.birthPlace) {
    uni.showToast({ title: '请选择出生地点', icon: 'none' })
    return
  }

  submitting.value = true

  try {
    // 计算八字
    const result = await calculateBazi({
      year: form.value.year,
      month: form.value.month,
      day: form.value.day,
      hour: form.value.hour,
      minute: form.value.minute,
      longitude: parseFloat(form.value.longitude),
      latitude: parseFloat(form.value.latitude),
      gender: form.value.gender,
      is_lunar: form.value.isLunar
    })

    // 保存结果
    profileStore.setBaziResult(result)

    // 如果已登录，创建档案
    if (userStore.isLoggedIn) {
      try {
        const profile = await profileStore.addProfile({
          name: form.value.name || undefined,
          gender: form.value.gender,
          birth_year: form.value.year,
          birth_month: form.value.month,
          birth_day: form.value.day,
          birth_hour: form.value.hour,
          birth_minute: form.value.minute,
          birth_longitude: form.value.longitude,
          birth_latitude: form.value.latitude,
          birth_place: form.value.birthPlace,
          is_lunar: form.value.isLunar
        })
        profileStore.selectProfile(profile)
      } catch (e) {
        console.error('创建档案失败', e)
      }
    }

    // 跳转到命盘页
    uni.navigateTo({ url: '/pages/chart/chart' })

  } catch (e) {
    console.error('排盘失败', e)
    uni.showToast({ title: '排盘失败，请重试', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  // 设置默认日期为今天
  const now = new Date()
  form.value.year = now.getFullYear()
  form.value.month = now.getMonth() + 1
  form.value.day = now.getDate()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 40rpx 30rpx;
  position: relative;
  overflow: hidden;
}

/* 背景装饰 */
.bg-decoration {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.star {
  position: absolute;
  width: 4rpx;
  height: 4rpx;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  animation: twinkle 3s infinite;
}

.star-1 { top: 10%; left: 20%; animation-delay: 0s; }
.star-2 { top: 30%; right: 15%; animation-delay: 1s; }
.star-3 { top: 50%; left: 10%; animation-delay: 2s; }

@keyframes twinkle {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}

/* 头部 */
.header {
  text-align: center;
  margin-bottom: 60rpx;
}

.title {
  font-size: 56rpx;
  font-weight: bold;
  color: #C34A36;
  display: block;
  letter-spacing: 8rpx;
}

.subtitle {
  font-size: 28rpx;
  color: #999;
  margin-top: 16rpx;
  display: block;
}

/* 表单卡片 */
.form-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 24rpx;
  padding: 40rpx;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.form-item {
  margin-bottom: 36rpx;
}

.label {
  font-size: 28rpx;
  color: #999;
  margin-bottom: 16rpx;
  display: block;
}

.input-field {
  width: 100%;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
  font-size: 30rpx;
  color: #fff;
  box-sizing: border-box;
}

.input-field.small {
  padding: 20rpx 24rpx;
}

.placeholder {
  color: #666;
}

/* 性别选择 */
.gender-picker {
  display: flex;
  gap: 20rpx;
}

.gender-option {
  flex: 1;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx;
  text-align: center;
  border: 1px solid transparent;
}

.gender-option.active {
  background: rgba(195, 74, 54, 0.3);
  border-color: #C34A36;
}

/* 日历切换 */
.calendar-switch {
  display: flex;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  overflow: hidden;
}

.switch-option {
  flex: 1;
  padding: 24rpx;
  text-align: center;
}

.switch-option.active {
  background: #C34A36;
}

/* 选择器样式 */
.picker-value {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.arrow {
  color: #666;
  font-size: 36rpx;
}

.location-picker {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 高级选项 */
.advanced-toggle {
  text-align: center;
  padding: 20rpx;
  color: #C34A36;
  font-size: 26rpx;
}

/* 提交按钮 */
.submit-btn {
  margin-top: 60rpx;
  width: 100%;
  padding: 32rpx;
  font-size: 36rpx;
  letter-spacing: 8rpx;
}

/* 登录提示 */
.login-tip {
  text-align: center;
  margin-top: 30rpx;
}

.login-tip text {
  color: #C34A36;
  font-size: 28rpx;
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
  align-items: flex-end;
  z-index: 100;
}

.modal-content {
  background: #1a1a1a;
  border-radius: 24rpx 24rpx 0 0;
  width: 100%;
  max-height: 70vh;
  overflow: hidden;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 30rpx 40rpx;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-title {
  font-size: 32rpx;
  font-weight: bold;
}

.modal-close {
  font-size: 48rpx;
  color: #999;
}

.city-list {
  padding: 20rpx;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20rpx;
}

.city-item {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12rpx;
  padding: 24rpx;
  text-align: center;
}
</style>
