<template>
  <view class="tool-call-indicator" v-if="toolCalls.length > 0">
    <view
      class="tool-item"
      v-for="(call, index) in displayCalls"
      :key="index"
    >
      <view class="tool-icon">
        <view class="spinner" v-if="call.status === 'running'" />
        <text class="check-icon" v-else-if="call.status === 'completed'">&#10003;</text>
        <text class="error-icon" v-else>&#10007;</text>
      </view>
      <text class="tool-text">{{ call.displayText }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { ToolCallEvent } from '../../api'

const props = defineProps<{
  toolCalls: ToolCallEvent[]
  isStreaming: boolean
}>()

interface DisplayCall {
  status: 'running' | 'completed' | 'failed'
  displayText: string
}

const displayCalls = computed<DisplayCall[]>(() => {
  const calls: DisplayCall[] = []

  for (let i = 0; i < props.toolCalls.length; i++) {
    const call = props.toolCalls[i]
    const nextCall = props.toolCalls[i + 1]

    if (call.type === 'tool_start') {
      // 检查是否有对应的 tool_end
      if (nextCall && nextCall.type === 'tool_end') {
        calls.push({
          status: 'completed',
          displayText: formatToolText(call.data, nextCall.data)
        })
      } else if (props.isStreaming && i === props.toolCalls.length - 1) {
        // 流式进行中，最后一个 tool_start 显示 running
        calls.push({
          status: 'running',
          displayText: call.data || '正在查阅古籍...'
        })
      } else {
        // 没有对应的 tool_end，视为完成（后端可能只发送了文本提示）
        calls.push({
          status: 'completed',
          displayText: call.data || '查阅完成'
        })
      }
    }
  }

  return calls
})

function formatToolText(startText: string, endText: string): string {
  // 根据后端返回的文本格式化显示
  if (startText.includes('查阅')) {
    return endText || '已查阅古籍'
  }
  return startText
}
</script>

<style scoped>
.tool-call-indicator {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  margin: 8rpx 0;
}

.tool-item {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 8rpx 16rpx;
  background: rgba(195, 74, 54, 0.08);
  border-radius: 8rpx;
  font-size: 24rpx;
}

.tool-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32rpx;
  height: 32rpx;
  flex-shrink: 0;
}

.spinner {
  width: 24rpx;
  height: 24rpx;
  border: 3rpx solid rgba(195, 74, 54, 0.3);
  border-top-color: #C34A36;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.check-icon {
  color: #4caf50;
  font-size: 24rpx;
}

.error-icon {
  color: #f44336;
  font-size: 24rpx;
}

.tool-text {
  color: #999;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
