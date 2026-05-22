/**
 * 打字机效果 composable
 * 将 SSE 流式文本以平滑的逐字效果显示
 */
import { ref, onUnmounted } from 'vue'

export interface TypewriterOptions {
  charsPerSecond?: number       // 正常打字速度，默认 30
  drainCharsPerSecond?: number  // 流结束后排空速度，默认 120
  onChunkDisplayed?: () => void // 每 chunk 显示后的回调（用于滚动）
}

export function useTypewriter(options: TypewriterOptions = {}) {
  const {
    charsPerSecond = 30,
    drainCharsPerSecond = 120,
    onChunkDisplayed,
  } = options

  const displayedText = ref('')
  const isFinished = ref(false)

  let rawBuffer = ''          // 原始完整文本
  let displayIndex = 0        // 当前已显示到的字符索引
  let timer: number | null = null
  let isDraining = false      // 是否正在快速排空
  let isRunning = false       // 消费循环是否正在运行

  // 平台检测
  const isH5 = typeof window !== 'undefined'

  function getInterval(): number {
    // 每 16ms 执行一次（约 60fps），每次推进的字符数由 charsPerSecond 决定
    return 16
  }

  function getCharsPerTick(): number {
    const cps = isDraining ? drainCharsPerSecond : charsPerSecond
    // 每 16ms 应该推进的字符数
    return cps / 60
  }

  function startConsumer() {
    if (isRunning) return
    isRunning = true

    const interval = getInterval()

    if (isH5) {
      let lastTime = 0
      let accumulator = 0

      const tick = (time: number) => {
        if (!isRunning) return

        const delta = time - lastTime
        lastTime = time
        accumulator += delta * (getCharsPerTick() / 16)

        while (accumulator >= 1 && displayIndex < rawBuffer.length) {
          const char = rawBuffer[displayIndex]
          // 正确处理多字节字符（emoji 等）
          const charCode = char.codePointAt(0)
          const charLength = charCode && charCode > 0xFFFF ? 2 : 1

          displayIndex += charLength
          accumulator -= 1
        }

        const newText = rawBuffer.slice(0, displayIndex)
        if (newText !== displayedText.value) {
          displayedText.value = newText
          onChunkDisplayed?.()
        }

        // 如果还有内容要显示，继续循环
        if (displayIndex < rawBuffer.length) {
          timer = requestAnimationFrame(tick) as unknown as number
        } else if (!isDraining && isFinished.value) {
          // 流已结束且内容全部显示
          isRunning = false
        } else {
          // 等待更多内容
          isRunning = false
        }
      }

      timer = requestAnimationFrame(tick) as unknown as number
    } else {
      // 小程序环境：使用 setInterval
      let accumulator = 0

      timer = setInterval(() => {
        if (!isRunning) return

        accumulator += getCharsPerTick()

        while (accumulator >= 1 && displayIndex < rawBuffer.length) {
          const char = rawBuffer[displayIndex]
          const charCode = char.codePointAt(0)
          const charLength = charCode && charCode > 0xFFFF ? 2 : 1

          displayIndex += charLength
          accumulator -= 1
        }

        const newText = rawBuffer.slice(0, displayIndex)
        if (newText !== displayedText.value) {
          displayedText.value = newText
          onChunkDisplayed?.()
        }

        if (displayIndex >= rawBuffer.length && isFinished.value) {
          stop()
        }
      }, interval) as unknown as number
    }
  }

  function stop() {
    isRunning = false
    if (timer !== null) {
      if (isH5) {
        cancelAnimationFrame(timer as number)
      } else {
        clearInterval(timer as number)
      }
      timer = null
    }
  }

  // 添加新的文本 chunk
  function pushChunk(text: string) {
    rawBuffer += text
    if (!isRunning && displayIndex < rawBuffer.length) {
      startConsumer()
    }
  }

  // 标记流式输出已完成，加速排空剩余内容
  function finish() {
    isFinished.value = true
    isDraining = true

    // 如果还有未显示的内容，立即启动快速排空
    if (displayIndex < rawBuffer.length && !isRunning) {
      startConsumer()
    }
  }

  // 重置打字机状态
  function reset() {
    stop()
    rawBuffer = ''
    displayIndex = 0
    displayedText.value = ''
    isFinished.value = false
    isDraining = false
    isRunning = false
  }

  // 立即显示全部内容（跳过动画）
  function showAll() {
    stop()
    displayedText.value = rawBuffer
    displayIndex = rawBuffer.length
    isFinished.value = true
  }

  // 组件卸载时清理
  onUnmounted(() => {
    stop()
  })

  return {
    displayedText,
    isFinished,
    pushChunk,
    finish,
    reset,
    showAll,
    stop,
  }
}
