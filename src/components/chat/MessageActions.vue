<template>
  <view class="message-actions">
    <view class="action-item" @tap="handleCopy">
      <text class="action-icon">&#128203;</text>
      <text class="action-text">复制</text>
    </view>
    <view class="action-item" @tap="handleRegenerate" v-if="isLastAssistant">
      <text class="action-icon">&#x21bb;</text>
      <text class="action-text">重新生成</text>
    </view>
    <view
      class="action-item"
      :class="{ active: feedback === 'up' }"
      @tap="handleFeedback('up')"
    >
      <text class="action-icon">&#128077;</text>
    </view>
    <view
      class="action-item"
      :class="{ active: feedback === 'down' }"
      @tap="handleFeedback('down')"
    >
      <text class="action-icon">&#128078;</text>
    </view>
  </view>
</template>

<script setup lang="ts">
const props = defineProps<{
  msgId: number
  content: string
  feedback?: 'up' | 'down' | null
  isLastAssistant: boolean
}>()

const emit = defineEmits<{
  copy: [msgId: number]
  regenerate: [msgId: number]
  feedback: [msgId: number, type: 'up' | 'down']
}>()

function handleCopy() {
  emit('copy', props.msgId)
}

function handleRegenerate() {
  emit('regenerate', props.msgId)
}

function handleFeedback(type: 'up' | 'down') {
  emit('feedback', props.msgId, type)
}
</script>

<style scoped>
.message-actions {
  display: flex;
  gap: 20rpx;
  align-items: center;
  margin-top: 8rpx;
  padding: 0 4rpx;
}

.action-item {
  display: flex;
  align-items: center;
  gap: 4rpx;
  padding: 4rpx 12rpx;
  border-radius: 4rpx;
  opacity: 0.5;
  transition: opacity 0.2s;
}

.action-item:active {
  opacity: 1;
  background: rgba(255, 255, 255, 0.05);
}

.action-item.active {
  opacity: 1;
}

.action-icon {
  font-size: 22rpx;
  color: #999;
}

.action-item.active .action-icon {
  color: #C34A36;
}

.action-text {
  font-size: 22rpx;
  color: #999;
}
</style>
