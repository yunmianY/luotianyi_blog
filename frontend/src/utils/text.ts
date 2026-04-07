// 移除 Markdown 标记，获取纯文本（用于摘要）
export function stripMarkdown(md: string): string {
  return md.replace(/[#*`>\[\]()_\-+=|\\]/g, '').replace(/\n+/g, ' ').trim();
}

// 截断文本
export function truncate(text: string, length: number): string {
  if (text.length <= length) return text;
  return text.slice(0, length) + '...';
}