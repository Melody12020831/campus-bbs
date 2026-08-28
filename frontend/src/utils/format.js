/** 将日期格式化为 zh-CN 本地化字符串，输入为空时返回 '-' */
export function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}
