/* static/js/api.js — API 调用封装 */

const API = '';  // 相对路径，适配任何域名（含 cj.mylost.top）

/**
 * 统一 API 请求封装
 * @param {string} path - API 路径（如 '/api/config'）
 * @param {object} options - fetch 选项
 * @returns {Promise<object>}
 */
async function apiFetch(path, options = {}) {
  const url = API + path;
  const opts = {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  };
  // 如果是 FormData，删除 Content-Type 让浏览器自动设置
  if (options.body instanceof FormData) {
    delete opts.headers['Content-Type'];
  }
  const r = await fetch(url, opts);
  return r.json();
}

/**
 * 获取配置（脱敏）
 * @returns {Promise<object>}
 */
async function getConfig() {
  return apiFetch('/api/config');
}

/**
 * 保存配置
 * @param {object} cfg - { appid, appsecret?, token }
 * @returns {Promise<object>}
 */
async function saveConfig(cfg) {
  return apiFetch('/api/config', {
    method: 'POST',
    body: JSON.stringify(cfg),
  });
}

/**
 * 获取 Access Token 状态
 * @returns {Promise<object>}
 */
async function getTokenStatus() {
  return apiFetch('/api/token');
}

/**
 * 获取粉丝列表（本地 DB）
 * @returns {Promise<array>}
 */
async function getFans() {
  return apiFetch('/api/user/fans');
}

/**
 * 获取粉丝统计
 * @returns {Promise<object>}
 */
async function getFansCount() {
  return apiFetch('/api/user/fans-count');
}

/**
 * 从微信 API 同步粉丝数据到本地
 * @returns {Promise<object>}
 */
async function syncFansFromWechat() {
  return apiFetch('/api/user/fans-sync', { method: 'POST' });
}

/**
 * 获取消息记录
 * @param {number} limit - 数量限制
 * @returns {Promise<array>}
 */
async function getMessages(limit = 100) {
  return apiFetch(`/api/message/messages?limit=${limit}`);
}

/**
 * 获取模板列表
 * @param {boolean} force - 是否强制刷新
 * @returns {Promise<object>}
 */
async function getTemplateList(force = false) {
  const suffix = force ? '?force_refresh=true' : '';
  return apiFetch('/api/message/template-list' + suffix);
}

/**
 * 获取模板参数结构
 * @param {string} templateId - 模板 ID
 * @returns {Promise<object>}
 */
async function getTemplateSchema(templateId) {
  return apiFetch('/api/message/template-schema?template_id=' + encodeURIComponent(templateId));
}

/**
 * 发送模板消息（单发）
 * @param {object} params - { openid, template_id, data, url?, client_msg_id? }
 * @returns {Promise<object>}
 */
async function sendTemplateMsg(params) {
  return apiFetch('/api/message/template-send', {
    method: 'POST',
    body: JSON.stringify(params),
  });
}

/**
 * 群发模板消息
 * @param {object} params - { template_id, data, url? }
 * @returns {Promise<object>}
 */
async function broadcastTemplateMsg(params) {
  return apiFetch('/api/message/template-broadcast', {
    method: 'POST',
    body: JSON.stringify(params),
  });
}

/**
 * Sandbox 创建测试模板（Cookie 鉴权，可自定义标题和内容）
 * @param {string} title - 模板标题（固定文字）
 * @param {string} content - 模板内容（支持 {{keyword.DATA}}）
 * @returns {Promise<object>}
 */
async function sandboxCreateTemplate(title, content) {
  return apiFetch('/api/message/sandbox-template-create', {
    method: 'POST',
    body: JSON.stringify({ title, content }),
  });
}

/**
 * Sandbox 删除测试模板（Cookie 鉴权）
 * @param {string} templateId
 * @returns {Promise<object>}
 */
async function sandboxDeleteTemplate(templateId) {
  return apiFetch('/api/message/sandbox-template-delete', {
    method: 'POST',
    body: JSON.stringify({ template_id: templateId }),
  });
}

/**
 * 获取未读消息数
 * @returns {Promise<object>}
 */
async function getUnreadCount() {
  return apiFetch('/api/message/messages-unread-count');
}

/**
 * 批量标记已读
 * @param {number[]} ids - 消息 ID 数组
 * @returns {Promise<object>}
 */
async function batchReadMessages(ids) {
  return apiFetch('/api/message/batch-read', {
    method: 'POST',
    body: JSON.stringify({ ids }),
  });
}

/**
 * 批量删除消息
 * @param {number[]} ids - 消息 ID 数组
 * @returns {Promise<object>}
 */
async function batchDeleteMessages(ids) {
  return apiFetch('/api/message/batch-delete', {
    method: 'POST',
    body: JSON.stringify({ ids }),
  });
}

/**
 * 获取粉丝详情（含消息记录）
 * @param {string} openid
 * @returns {Promise<object>}
 */
async function getFanDetail(openid) {
  return apiFetch('/api/user/fan-detail/' + encodeURIComponent(openid));
}

/**
 * 通用 POST 请求
 * @param {string} path - API 路径
 * @param {object} body - 请求体
 * @returns {Promise<object>}
 */
async function postApi(path, body = {}) {
  return apiFetch(path, {
    method: 'POST',
    body: JSON.stringify(body),
  });
}

/**
 * 通用 GET 请求
 * @param {string} path - API 路径
 * @returns {Promise<object>}
 */
async function getApi(path) {
  return apiFetch(path);
}
