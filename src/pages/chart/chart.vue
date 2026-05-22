<template>
  <view class="page">
    <!-- 无数据提示 -->
    <view class="empty" v-if="!baziResult">
      <text class="empty-text">暂无命盘数据</text>
      <button class="btn-primary" @tap="goBack">返回排盘</button>
    </view>

    <!-- 命盘内容 -->
    <view class="content" v-if="baziResult">
      <!-- 四柱八字 -->
      <view class="card pillars-card">
        <view class="card-title">四柱八字</view>
        <view class="pillars-grid">
          <view class="pillar-header" v-for="label in ['年柱', '月柱', '日柱', '时柱']" :key="label">
            <text>{{ label }}</text>
          </view>
          <view class="pillar-row">
            <text class="gan" v-for="p in pillars" :key="p.gan" :style="{ color: getWuxingColor(p.wuxing.gan) }">
              {{ p.gan }}
            </text>
          </view>
          <view class="pillar-row">
            <text class="zhi" v-for="p in pillars" :key="p.zhi" :style="{ color: getWuxingColor(p.wuxing.zhi) }">
              {{ p.zhi }}
            </text>
          </view>
        </view>
        <!-- 藏干 -->
        <view class="canggan-row">
          <view class="canggan-item" v-for="p in pillars" :key="p.gan_zhi">
            <text class="canggan-text">{{ p.canggan.join(' ') }}</text>
          </view>
        </view>
      </view>

      <!-- 日主信息 -->
      <view class="card day-master-card">
        <view class="card-title">日主</view>
        <view class="day-master-content">
          <text class="gan-large" :style="{ color: getWuxingColor(baziResult.day_master.wuxing) }">
            {{ baziResult.day_master.gan }}
          </text>
          <text class="wuxing-label">{{ baziResult.day_master.wuxing }}命</text>
        </view>
      </view>

      <!-- 十神配置 -->
      <view class="card shishen-card">
        <view class="card-title">十神配置</view>
        <view class="shishen-grid">
          <view class="shishen-item" v-for="(s, key) in baziResult.shishen" :key="key">
            <text class="pillar-label">{{ pillarLabels[key] }}</text>
            <text class="shishen-text">{{ s.gan_shishen }}</text>
          </view>
        </view>
      </view>

      <!-- 五行分布 -->
      <view class="card wuxing-card">
        <view class="card-title">五行能量分布</view>
        <view class="wuxing-bars">
          <view class="wuxing-bar" v-for="wx in wuxingOrder" :key="wx">
            <view class="wuxing-label-row">
              <text class="wx-name" :style="{ color: getWuxingColor(wx) }">{{ wx }}</text>
              <text class="wx-count">{{ baziResult.wuxing_count[wx] }}个</text>
            </view>
            <view class="bar-track">
              <view
                class="bar-fill"
                :style="{ width: getBarWidth(wx), background: getWuxingColor(wx) }"
              ></view>
            </view>
          </view>
        </view>
      </view>

      <!-- 大运 -->
      <view class="card dayun-card" v-if="baziResult.dayun && baziResult.dayun.length > 0">
        <view class="card-title">大运时间轴</view>
        <scroll-view class="dayun-scroll" scroll-x>
          <view class="dayun-list">
            <view
              class="dayun-item"
              v-for="(d, idx) in baziResult.dayun.slice(0, 8)"
              :key="idx"
            >
              <text class="dayun-gz">{{ d.gan_zhi }}</text>
              <text class="dayun-age">{{ d.start_age }}-{{ d.end_age }}岁</text>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- 操作按钮 -->
      <view class="action-buttons">
        <button class="btn-primary chat-btn" @tap="goChat">
          开始 AI 解读
        </button>
        <button class="btn-secondary" @tap="goBack">
          重新排盘
        </button>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useProfileStore } from '../../stores/profile'
import type { BaziResult, PillarData } from '../../api'

const profileStore = useProfileStore()

const baziResult = computed<BaziResult | null>(() => profileStore.currentBazi)

const pillars = computed<PillarData[]>(() => {
  if (!baziResult.value) return []
  return [
    baziResult.value.four_pillars.year,
    baziResult.value.four_pillars.month,
    baziResult.value.four_pillars.day,
    baziResult.value.four_pillars.hour
  ]
})

const pillarLabels: Record<string, string> = {
  year: '年柱',
  month: '月柱',
  day: '日柱',
  hour: '时柱'
}

const wuxingOrder = ['金', '木', '水', '火', '土']

// 五行颜色映射
const wuxingColors: Record<string, string> = {
  '金': '#C0C0C0',
  '木': '#4A7C59',
  '水': '#1A1A2E',
  '火': '#C34A36',
  '土': '#B8860B'
}

function getWuxingColor(wx: string): string {
  return wuxingColors[wx] || '#fff'
}

function getBarWidth(wx: string): string {
  if (!baziResult.value) return '0%'
  const count = baziResult.value.wuxing_count[wx] || 0
  const max = 8 // 最大可能数量
  return `${(count / max) * 100}%`
}

function goChat() {
  uni.navigateTo({ url: '/pages/chat/chat' })
}

function goBack() {
  uni.navigateBack()
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 30rpx;
}

/* 空状态 */
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 200rpx;
}

.empty-text {
  color: #999;
  font-size: 32rpx;
  margin-bottom: 40rpx;
}

/* 卡片通用样式 */
.card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.card-title {
  font-size: 28rpx;
  color: #C34A36;
  margin-bottom: 24rpx;
  letter-spacing: 4rpx;
}

/* 四柱八字 */
.pillars-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10rpx;
}

.pillar-header {
  text-align: center;
  padding: 16rpx;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8rpx;
}

.pillar-header text {
  font-size: 24rpx;
  color: #999;
}

.pillar-row {
  display: contents;
}

.gan, .zhi {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30rpx 20rpx;
  font-size: 48rpx;
  font-weight: bold;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 8rpx;
  margin-top: 8rpx;
}

.zhi {
  font-size: 44rpx;
}

/* 藏干 */
.canggan-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10rpx;
  margin-top: 16rpx;
}

.canggan-item {
  text-align: center;
  padding: 12rpx;
}

.canggan-text {
  font-size: 22rpx;
  color: #999;
}

/* 日主 */
.day-master-card {
  text-align: center;
}

.day-master-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx;
}

.gan-large {
  font-size: 80rpx;
  font-weight: bold;
}

.wuxing-label {
  font-size: 32rpx;
  color: #999;
  margin-top: 10rpx;
}

/* 十神 */
.shishen-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20rpx;
}

.shishen-item {
  text-align: center;
  padding: 20rpx;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12rpx;
}

.pillar-label {
  font-size: 22rpx;
  color: #999;
  display: block;
}

.shishen-text {
  font-size: 28rpx;
  color: #fff;
  margin-top: 10rpx;
  display: block;
}

/* 五行分布 */
.wuxing-bars {
  padding: 10rpx 0;
}

.wuxing-bar {
  margin-bottom: 20rpx;
}

.wuxing-label-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.wx-name {
  font-size: 28rpx;
  font-weight: bold;
}

.wx-count {
  font-size: 24rpx;
  color: #999;
}

.bar-track {
  height: 16rpx;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8rpx;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 8rpx;
  transition: width 0.3s ease;
}

/* 大运 */
.dayun-scroll {
  white-space: nowrap;
}

.dayun-list {
  display: inline-flex;
  gap: 20rpx;
  padding: 10rpx 0;
}

.dayun-item {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 30rpx;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12rpx;
  min-width: 100rpx;
}

.dayun-gz {
  font-size: 32rpx;
  font-weight: bold;
  color: #C34A36;
}

.dayun-age {
  font-size: 22rpx;
  color: #999;
  margin-top: 8rpx;
}

/* 操作按钮 */
.action-buttons {
  margin-top: 40rpx;
  display: flex;
  gap: 20rpx;
}

.chat-btn {
  flex: 2;
}

.btn-secondary {
  flex: 1;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border-radius: 50rpx;
  padding: 24rpx;
  font-size: 28rpx;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.2);
}
</style>