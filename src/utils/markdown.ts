/**
 * Markdown 预处理工具
 * 将原始 Markdown 文本预处理为 mp-html 可渲染的 HTML
 */

/**
 * 预处理 Markdown 文本
 * - 中文方括号 【】 转 <strong>
 * - 标准 Markdown 粗体、斜体、代码等语法转换
 */
export function preprocessMarkdown(text: string): string {
  if (!text) return ''

  let result = text

  // 1. 中文方括号加粗
  result = result.replace(/【([^】]+)】/g, '<strong>【$1】</strong>')

  // 2. 代码块 (``` ... ```)
  result = result.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const langAttr = lang ? `data-lang="${lang}"` : ''
    return `<pre class="code-block" ${langAttr}><code>${escapeHtml(code.trim())}</code></pre>`
  })

  // 3. 行内代码 (`code`)
  result = result.replace(/`([^`\n]+)`/g, '<code class="inline-code">$1</code>')

  // 4. 粗体 (**text** 或 __text__)
  result = result.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  result = result.replace(/__([^_]+)__/g, '<strong>$1</strong>')

  // 5. 斜体 (*text* 或 _text_)
  result = result.replace(/\*([^*]+)\*/g, '<em>$1</em>')

  // 6. 标题 (## text)
  result = result.replace(/^### (.+)$/gm, '<h3>$1</h3>')
  result = result.replace(/^## (.+)$/gm, '<h2>$1</h2>')
  result = result.replace(/^# (.+)$/gm, '<h1>$1</h1>')

  // 7. 引用 (> text)
  result = result.replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')

  // 8. 无序列表 (- text 或 * text)
  result = result.replace(/^[\-\*] (.+)$/gm, '<li>$1</li>')
  // 合并连续的 <li> 为 <ul>
  result = result.replace(/(<li>.*<\/li>\n?)+/g, (match) => {
    return `<ul>${match}</ul>`
  })

  // 9. 有序列表 (1. text)
  result = result.replace(/^\d+\. (.+)$/gm, '<li>$1</li>')

  // 10. 链接 [text](url)
  result = result.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>')

  // 11. 换行转 <br/>（但保留 HTML 标签内的换行）
  result = result.replace(/\n/g, '<br/>')

  // 12. 合并连续的 <br/>（避免代码块中出现多余换行）
  result = result.replace(/(<br\/>){3,}/g, '<br/><br/>')

  return result
}

/**
 * HTML 转义（用于代码块内容）
 */
function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;')
}
