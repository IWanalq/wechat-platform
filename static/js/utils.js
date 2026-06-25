/* static/js/utils.js — 工具函数 */

/**
 * 时间戳转可读字符串
 * @param {number} ts - Unix 时间戳（秒）
 * @returns {string}
 */
function ts2str(ts) {
  if (!ts) return '-';
  return new Date(ts * 1000).toLocaleString('zh-CN', { hour12: false });
}

/**
 * 显示 Toast 提示
 * @param {string} msg - 提示消息
 * @param {'success'|'error'} type - 提示类型
 */
function showToast(msg, type = 'success') {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.className = 'toast ' + type;
  t.style.display = 'block';
  setTimeout(() => { t.style.display = 'none'; }, 3000);
}

/**
 * 复制文本到剪贴板
 * @param {string} text - 要复制的文本
 * @returns {Promise<void>}
 */
async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
    showToast('已复制到剪贴板');
  } catch (e) {
    showToast('复制失败', 'error');
  }
}

/**
 * 安全解析 JSON
 * @param {string} str - JSON 字符串
 * @returns {object|null}
 */
function safeJsonParse(str) {
  try {
    return JSON.parse(str);
  } catch (e) {
    return null;
  }
}

/**
 * 截断字符串
 * @param {string} str - 原字符串
 * @param {number} len - 最大长度
 * @returns {string}
 */
function truncate(str, len = 20) {
  if (!str) return '-';
  return str.length > len ? str.slice(0, len) + '...' : str;
}
