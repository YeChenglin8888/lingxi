<template>
  <view class="code-block">
    <view class="code-header">
      <text class="code-lang" v-if="lang">{{ lang }}</text>
      <view class="code-copy" @tap="handleCopy">
        <text>{{ copied ? '已复制' : '复制' }}</text>
      </view>
    </view>
    <view class="code-body">
      <text class="code-text">{{ code }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = defineProps<{
  code: string
  lang?: string
}>()

const copied = ref(false)

function handleCopy() {
  uni.setClipboardData({
    data: props.code,
    success: () => {
      copied.value = true
      setTimeout(() => {
        copied.value = false
      }, 2000)
    }
  })
}
</script>

<style scoped>
.code-block {
  margin: 12rpx 0;
  border-radius: 8rpx;
  overflow: hidden;
  border: 1px solid #333;
}

.code-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #2d2d2d;
  padding: 12rpx 20rpx;
}

.code-lang {
  font-size: 22rpx;
  color: #999;
  text-transform: lowercase;
}

.code-copy {
  font-size: 22rpx;
  color: #C34A36;
  padding: 4rpx 16rpx;
  border-radius: 4rpx;
  background: rgba(195, 74, 54, 0.2);
}

.code-body {
  background: #1e1e1e;
  padding: 20rpx;
  overflow-x: auto;
}

.code-text {
  font-family: 'Courier New', Courier, monospace;
  font-size: 24rpx;
  line-height: 1.5;
  color: #ddd;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
