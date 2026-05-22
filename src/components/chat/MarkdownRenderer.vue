<template>
  <view class="markdown-renderer">
    <mp-html
      :content="renderedHtml"
      :lazy-load="true"
      :selectable="true"
    />
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { preprocessMarkdown } from '../../utils/markdown'

const props = defineProps<{
  content: string
}>()

const renderedHtml = computed(() => preprocessMarkdown(props.content))
</script>

<style scoped>
.markdown-renderer {
  font-size: 28rpx;
  line-height: 1.7;
  word-break: break-word;
}

/* 深色主题下的 Markdown 样式 */
.markdown-renderer :deep(h1),
.markdown-renderer :deep(h2),
.markdown-renderer :deep(h3) {
  color: #e0e0e0;
  margin: 16rpx 0 8rpx;
  font-weight: 600;
}

.markdown-renderer :deep(h1) { font-size: 36rpx; }
.markdown-renderer :deep(h2) { font-size: 32rpx; }
.markdown-renderer :deep(h3) { font-size: 30rpx; }

.markdown-renderer :deep(strong) {
  color: #C34A36;
  font-weight: 600;
}

.markdown-renderer :deep(em) {
  font-style: italic;
  color: #ccc;
}

.markdown-renderer :deep(blockquote) {
  border-left: 4rpx solid #C34A36;
  padding-left: 16rpx;
  margin: 12rpx 0;
  color: #999;
  background: rgba(195, 74, 54, 0.1);
  padding: 12rpx 16rpx;
  border-radius: 4rpx;
}

.markdown-renderer :deep(ul),
.markdown-renderer :deep(ol) {
  padding-left: 24rpx;
  margin: 8rpx 0;
}

.markdown-renderer :deep(li) {
  margin: 4rpx 0;
  color: #ddd;
}

.markdown-renderer :deep(a) {
  color: #C34A36;
  text-decoration: underline;
}

.markdown-renderer :deep(.inline-code) {
  background: rgba(255, 255, 255, 0.1);
  padding: 4rpx 8rpx;
  border-radius: 4rpx;
  font-family: 'Courier New', Courier, monospace;
  font-size: 26rpx;
  color: #ff9;
}

.markdown-renderer :deep(.code-block) {
  background: #1e1e1e;
  border: 1px solid #333;
  border-radius: 8rpx;
  padding: 20rpx;
  margin: 12rpx 0;
  overflow-x: auto;
  font-family: 'Courier New', Courier, monospace;
  font-size: 24rpx;
  line-height: 1.5;
  color: #ddd;
}

.markdown-renderer :deep(pre) {
  margin: 0;
}
</style>
