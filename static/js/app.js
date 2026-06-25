/* static/js/app.js — 主应用逻辑 */
/* 依赖：utils.js、api.js（需在 HTML 中按序引入） */

let currentTab = 'dashboard';

// ─── Tab 切换 ─────────────────────────────────────────────────────────
function switchTab(name) {
  currentTab = name;
  document.querySelectorAll('.nav-tab').forEach((t, i) => {
    const pages = ['dashboard', 'fans', 'send', 'logs', 'msgs', 'settings', 'api'];
    t.classList.toggle('active', pages[i] === name);
  });
  document.querySelectorAll('.page').forEach(p => {
    p.classList.toggle('active', p.id === 'page-' + name);
  });
  // 进入各 Tab 时刷新数据
  if (name === 'fans') { loadFans().then(() => { if (document.getElementById('fan-badge').textContent === '0') syncFans(); }); }
  if (name === 'logs') loadLogs();
  if (name === 'msgs') loadMsgs();
  if (name === 'settings') { loadConfig(); checkToken(); }
  if (name === 'send') { loadFansHint(); loadTemplates(); loadFanSelector(); }
  if (name === 'api') initApiDebug();
}

// ─── 状态检测 ─────────────────────────────────────────────────────────
async function checkStatus() {
  try {
    const r = await getConfig();
    const ok = r.appid && !r.appid.startsWith('YOUR');
    const dot = document.getElementById('status-dot');
    const txt = document.getElementById('status-text');
    dot.className = 'dot ' + (ok ? 'green' : '');
    txt.textContent = ok ? '已配置' : '未配置';
  } catch (e) {
    document.getElementById('status-text').textContent = '服务异常';
  }
}

// ─── 概览 ───────────────────────────────────────────────────────────
async function loadDashboard() {
  const [cnt, msgs] = await Promise.all([
    getFansCount(),
    getMessages(5),
  ]);
  document.getElementById('cnt-sub').textContent = cnt.subscribed ?? '—';
  document.getElementById('cnt-unsub').textContent = cnt.unsubscribed ?? '—';
  document.getElementById('cnt-msg').textContent = msgs.length ?? '—';

  const tbody = document.getElementById('recent-msgs');
  if (!msgs.length) {
    tbody.innerHTML = '<tr><td colspan="4" class="empty">暂无消息记录</td></tr>';
    return;
  }
  tbody.innerHTML = msgs.map(m => `
    <tr>
      <td>${ts2str(m.created_at)}</td>
      <td class="openid" title="${m.openid}">${m.openid}</td>
      <td style="font-size:11px;">${m.template_id}</td>
      <td><span class="badge-status ${m.status==='success'?'ok':'fail'}">${m.status}</span></td>
    </tr>`).join('');
}

// ─── 粉丝列表 ───────────────────────────────────────────────────────
let fansSyncing = false;

async function loadFans() {
  const fans = await getFans();
  document.getElementById('fan-badge').textContent = fans.length;
  const tbody = document.getElementById('fans-table');
  if (!fans.length) {
    tbody.innerHTML = '<tr><td colspan="5" class="empty">暂无粉丝，请先扫码关注测试号，然后点击"从微信同步"</td></tr>';
    return;
  }
  tbody.innerHTML = fans.map(f => `
    <tr style="cursor:pointer;" onclick="openFanDetail('${f.openid}')">
      <td class="openid" title="${f.openid}">${f.openid}</td>
      <td>${f.nickname || '用户-' + f.openid.slice(-8)}</td>
      <td><span class="badge-sub ${f.subscribed?'yes':'no'}">${f.subscribed?'已关注':'已取关'}</span></td>
      <td>${ts2str(f.created_at)}</td>
      <td>
        <button class="btn btn-sm btn-secondary" onclick="event.stopPropagation(); fillOpenid('${f.openid}')">填入发送</button>
      </td>
    </tr>`).join('');
}

async function syncFans(force = false) {
  if (fansSyncing && !force) return;
  fansSyncing = true;
  const btn = document.getElementById('btn-sync-fans');
  btn.disabled = true;
  btn.textContent = '同步中...';
  try {
    const r = await syncFansFromWechat();
    if (r.errcode) {
      showToast('同步失败: ' + r.errmsg, 'error');
    } else {
      showToast(r.msg || `同步完成：${r.synced} 条记录`);
    }
    await loadFans();
    // 同时刷新概览页数据
    loadDashboard();
  } catch (e) {
    showToast('同步请求失败', 'error');
  } finally {
    fansSyncing = false;
    btn.disabled = false;
    btn.textContent = '从微信同步';
  }
}

function fillOpenid(openid) {
  document.getElementById('s-openid').value = openid;
  switchTab('send');
  showToast('OpenID 已填入发送表单');
}

// ─── 发送消息 ───────────────────────────────────────────────────────
async function loadFansHint() {
  const cnt = await getFansCount();
  document.getElementById('broadcast-hint').textContent =
    `将发送给 ${cnt.subscribed} 位订阅粉丝`;
}

async function loadTemplates(force = false) {
  const row = document.getElementById('tpl-table');
  const hintEl = document.getElementById('tpl-cache-hint');
  row.innerHTML = '<tr><td colspan="5" class="loading">加载中...</td></tr>';

  try {
    const data = await getTemplateList(force);
    const tpls = data.data?.template_list || data.template_list || [];
    hintEl.textContent = data.cached ? '(缓存)' : '';

    if (!tpls.length) {
      row.innerHTML = '<tr><td colspan="5" class="empty">暂无模板，请先在上方"添加新模板"中添加，或前往<a href="https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo" target="_blank">测试号后台</a>"模板消息接口"添加</td></tr>';
      return;
    }

    row.innerHTML = tpls.map(t => {
      const preview = (t.content || '')
        .replace(/\{\{/g, '').replace(/\.DATA\}\}/g, '')
        .replace(/\n/g, ' ').slice(0, 50) + (t.content?.length > 50 ? '...' : '');
      return `
        <tr>
          <td style="font-weight:500;">${t.title}</td>
          <td class="openid" title="${t.template_id}" style="font-size:11px;">${t.template_id}</td>
          <td style="font-size:12px;color:#666;">${t.primary_industry || ''} / ${t.deputy_industry || ''}</td>
          <td style="font-size:12px;color:#888;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${preview || '-'}</td>
          <td>
            <button class="btn btn-sm btn-primary" onclick="useTemplate('${t.template_id}','${t.title.replace(/'/g, "\\'")}')">单发</button>
            <button class="btn btn-sm btn-secondary" onclick="useTemplateBroadcast('${t.template_id}','${t.title.replace(/'/g, "\\'")}')">群发</button>
            <button class="btn btn-sm btn-danger" onclick="sandboxTemplateDelete('${t.template_id}')" title="通过 Sandbox 删除">删除</button>
          </td>
        </tr>`;
    }).join('');

    showToast(`加载了 ${tpls.length} 个模板`);
    // 模板加载后刷新引导
    renderTemplateGuide();
  } catch (e) {
    row.innerHTML = '<tr><td colspan="5" class="empty">加载失败，请确认已配置 AppID/AppSecret</td></tr>';
    showToast('加载模板失败', 'error');
  }
}

async function addTemplate() {
  const shortId = document.getElementById('tpl-short-id').value.trim();
  if (!shortId) { showToast('请输入模板库编号', 'error'); return; }
  const btn = document.getElementById('btn-tpl-add');
  btn.disabled = true; btn.textContent = '添加中...';
  try {
    const r = await postApi('/api/message/template-add', { template_id_short: shortId });
    if (r.errcode === 0) {
      showToast('模板添加成功！template_id: ' + (r.data?.template_id || ''));
      document.getElementById('tpl-short-id').value = '';
      loadTemplates(true);
    } else {
      showToast('添加失败: ' + (r.errmsg || '未知错误'), 'error');
    }
  } catch (e) {
    showToast('请求失败', 'error');
  }
  btn.disabled = false; btn.textContent = '从模板库添加';
}

// ─── Sandbox 创建测试模板 ───────────────────────────────────────────
function fillSbDemo() {
  document.getElementById('sb-tpl-title').value = '消息提醒';
  document.getElementById('sb-tpl-content').value = '{{first.DATA}}\n消息内容：{{keyword1.DATA}}\n时间：{{keyword2.DATA}}\n{{remark.DATA}}';
}

async function sandboxTemplateCreate() {
  const title = document.getElementById('sb-tpl-title').value.trim();
  const content = document.getElementById('sb-tpl-content').value.trim();
  if (!title) { showToast('请输入模板标题', 'error'); return; }
  if (!content) { showToast('请输入模板内容', 'error'); return; }

  const btn = document.getElementById('btn-sb-create');
  const resultEl = document.getElementById('sb-create-result');
  btn.disabled = true; btn.textContent = '创建中...';
  resultEl.innerHTML = '';

  try {
    const r = await sandboxCreateTemplate(title, content);
    if (r.errcode === 0) {
      resultEl.innerHTML = `<span style="color:green;">✓ 创建成功</span> &nbsp; 模板ID: <code>${r.data?.template_id || ''}</code>`;
      document.getElementById('sb-tpl-title').value = '';
      document.getElementById('sb-tpl-content').value = '';
      showToast('测试模板创建成功');
      loadTemplates(true);
    } else {
      resultEl.innerHTML = `<span style="color:red;">✗ 创建失败: ${r.errmsg || '未知错误'}</span>`;
      showToast('创建失败: ' + (r.errmsg || '未知错误'), 'error');
    }
  } catch (e) {
    resultEl.innerHTML = '<span style="color:red;">✗ 请求失败</span>';
    showToast('请求失败', 'error');
  }
  btn.disabled = false; btn.textContent = '创建测试模板';
}

async function sandboxTemplateDelete(templateId) {
  if (!confirm('确定要通过 Sandbox 删除模板 ' + templateId + ' 吗？')) return;
  try {
    const r = await sandboxDeleteTemplate(templateId);
    if (r.errcode === 0) {
      showToast('模板已删除');
      loadTemplates(true);
    } else {
      showToast('删除失败: ' + (r.errmsg || '未知错误'), 'error');
    }
  } catch (e) {
    showToast('请求失败', 'error');
  }
}

// 加载粉丝下拉列表
async function loadFanSelector() {
  const sel = document.getElementById('s-openid-select');
  if (!sel) return;
  try {
    const fans = await getFans();
    const subbed = fans.filter(f => f.subscribed);
    if (!subbed.length) {
      sel.innerHTML = '<option value="">— 暂无订阅粉丝，请先同步 —</option>';
      return;
    }
    sel.innerHTML = '<option value="">— 选择粉丝（共 ' + subbed.length + ' 人）—</option>' +
      subbed.map(f => `<option value="${f.openid}">${f.nickname || '用户-' + f.openid.slice(-8)} (${f.openid.slice(0,10)}...)</option>`).join('');
  } catch (e) {
    sel.innerHTML = '<option value="">— 加载失败 —</option>';
  }
}

function onFanSelect(mode) {
  const sel = document.getElementById('s-openid-select');
  const input = document.getElementById('s-openid');
  if (sel.value) {
    input.value = sel.value;
  }
}

/** 快速测试：自动填充第一个粉丝 + 第一个模板 + 示例数据并发送 */
async function testSendMsg() {
  showToast('正在准备测试数据...');
  // 1. 获取粉丝
  const fans = await getFans();
  const subbed = fans.filter(f => f.subscribed);
  if (!subbed.length) { showToast('没有订阅粉丝，请先去粉丝管理页同步', 'error'); return; }
  const openid = subbed[0].openid;
  document.getElementById('s-openid').value = openid;

  // 2. 获取模板
  const tplData = await getTemplateList();
  const tpls = tplData.data?.template_list || tplData.template_list || [];
  if (!tpls.length) { showToast('没有可用模板，请先添加模板', 'error'); return; }
  const tpl = tpls[0];
  document.getElementById('s-tplid').value = tpl.template_id;

  // 3. 构造示例数据
  try {
    const schema = await getTemplateSchema(tpl.template_id);
    if (schema.keys && schema.keys.length) {
      const dataObj = {};
      schema.keys.forEach(k => { dataObj[k] = { "value": "测试-" + k, "color": "#173177" }; });
      document.getElementById('s-data').value = JSON.stringify(dataObj, null, 2);
    }
  } catch(e) {}

  // 4. 自动发送
  showToast(`准备发送给 ${openid.slice(0,10)}... 使用模板"${tpl.title}"`);
  setTimeout(() => sendSingle(), 500);
}

async function useTemplate(tplId, title) {
  document.getElementById('s-tplid').value = tplId;
  try {
    const schema = await getTemplateSchema(tplId);
    if (schema.keys && schema.keys.length) {
      const dataObj = {};
      schema.keys.forEach(k => { dataObj[k] = { "value": "" }; });
      document.getElementById('s-data').value = JSON.stringify(dataObj, null, 2);
      showToast(`模板"${title}"已填入，请补充 data 中各字段的 value`);
    } else {
      document.getElementById('s-data').value = '';
      showToast(`模板"${title}"已填入，该模板无占位参数`);
    }
  } catch (e) {
    showToast('获取模板参数结构失败，请手动填写 data', 'error');
  }
}

function useTemplateBroadcast(tplId, title) {
  document.getElementById('b-tplid').value = tplId;
  getTemplateSchema(tplId).then(schema => {
    if (schema.keys && schema.keys.length) {
      const dataObj = {};
      schema.keys.forEach(k => { dataObj[k] = { "value": "" }; });
      document.getElementById('b-data').value = JSON.stringify(dataObj, null, 2);
    }
    showToast(`模板"${title}"已填入群发表单`);
  }).catch(() => showToast(`模板"${title}"已填入群发表单，请手动填写 data`, 'error'));
}

function fillDemo() {
  document.getElementById('s-data').value = JSON.stringify({
    "first":    {"value": "您好，这是一条来自测试平台的通知", "color": "#173177"},
    "keyword1": {"value": "测试项目"},
    "keyword2": {"value": new Date().toLocaleString('zh-CN', {hour12:false})},
    "remark":   {"value": "感谢您的使用，如有问题请联系管理员"}
  }, null, 2);
}

async function sendSingle() {
  const openid = document.getElementById('s-openid').value.trim();
  const tpl_id = document.getElementById('s-tplid').value.trim();
  const url    = document.getElementById('s-url').value.trim();
  const dataRaw = document.getElementById('s-data').value.trim();
  const client_msg_id = document.getElementById('s-msgid').value.trim();

  if (!openid || !tpl_id || !dataRaw) { showToast('OpenID、模板ID、数据均不能为空', 'error'); return; }

  let data;
  try { data = JSON.parse(dataRaw); } catch (e) { showToast('模板数据 JSON 格式错误', 'error'); return; }

  const btn = document.getElementById('btn-send-single');
  btn.disabled = true; btn.textContent = '发送中...';

  const body = { openid, template_id: tpl_id, data, url };
  if (client_msg_id) body.client_msg_id = client_msg_id;

  const result = await sendTemplateMsg(body);

  btn.disabled = false; btn.textContent = '发送';
  const box = document.getElementById('single-result');
  box.textContent = JSON.stringify(result, null, 2);
  box.className = 'result-box show';

  if (result.errcode === 0) showToast('发送成功！');
  else showToast('发送失败: ' + result.errmsg, 'error');
}

async function sendBroadcast() {
  const tpl_id = document.getElementById('b-tplid').value.trim();
  const url    = document.getElementById('b-url').value.trim();
  const dataRaw = document.getElementById('b-data').value.trim();

  if (!tpl_id || !dataRaw) { showToast('模板ID 和数据不能为空', 'error'); return; }

  let data;
  try { data = JSON.parse(dataRaw); } catch (e) { showToast('JSON 格式错误', 'error'); return; }

  if (!confirm('确认群发给所有订阅粉丝？')) return;

  const btn = document.getElementById('btn-send-broadcast');
  btn.disabled = true; btn.textContent = '群发中...';

  const result = await broadcastTemplateMsg({ template_id: tpl_id, data, url });

  btn.disabled = false; btn.textContent = '群发';
  const box = document.getElementById('broadcast-result');
  box.textContent = JSON.stringify(result, null, 2);
  box.className = 'result-box show';

  showToast(`群发完成：${result.success}/${result.total} 成功`);
}

// ─── 消息记录 ───────────────────────────────────────────────────────
async function loadLogs() {
  const msgs = await getMessages(100);
  const tbody = document.getElementById('logs-table');
  if (!msgs.length) {
    tbody.innerHTML = '<tr><td colspan="5" class="empty">暂无记录</td></tr>';
    return;
  }
  tbody.innerHTML = msgs.map(m => {
    let summary = '-';
    try {
      const d = safeJsonParse(m.content);
      const first = d ? Object.values(d)[0] : null;
      summary = first?.value || '-';
      summary = truncate(summary, 20);
    } catch (e) {}
    return `
      <tr>
        <td>${ts2str(m.created_at)}</td>
        <td class="openid" title="${m.openid}">${m.openid}</td>
        <td style="font-size:11px; max-width:160px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${m.template_id}</td>
        <td><span class="badge-status ${m.status==='success'?'ok':'fail'}">${m.status}</span></td>
        <td style="font-size:12px; color:#666;">${summary}</td>
      </tr>`;
  }).join('');
}

// ─── 配置 ───────────────────────────────────────────────────────────
async function loadConfig() {
  const cfg = await getConfig();
  document.getElementById('cfg-appid').value = cfg.appid || '';
  document.getElementById('cfg-token').value = cfg.token || '';
  // AppSecret：回填真实值，默认 password 类型隐藏，眼睛可切换
  document.getElementById('cfg-appsecret').value = cfg.appsecret || '';
  document.getElementById('cfg-appsecret').type = 'password';
  document.getElementById('eye-toggle').textContent = '👁️';
  // 关注二维码 URL 回填 + 展示
  const qrcodeInput = document.getElementById('cfg-qrcode-url');
  if (qrcodeInput) qrcodeInput.value = cfg.qrcode_url || '';
  updateQrcodeDisplay(cfg.qrcode_url || '');
  // 刷新对接信息展示区
  // 自动检测协议：与当前访问管理页的协议保持一致
  const protocol = window.location.protocol.replace(':', '');
  const domain = window.location.hostname || 'cj.mylost.top';
  document.getElementById('setup-url').textContent = `${protocol}://${domain}/wx`;
  document.getElementById('setup-token').textContent = cfg.token || '（请先保存配置）';
  // 协议提醒：仅当检测为 https 时提示（微信测试号后台可能不认 https）
  const warnEl = document.getElementById('setup-protocol-warn');
  if (warnEl) {
    if (window.location.protocol === 'https:') {
      warnEl.style.display = 'block';
      const p = warnEl.querySelector('#warn-protocol');
      if (p) p.textContent = 'https';
    } else {
      warnEl.style.display = 'none';
    }
  }
}

async function copySetup(id) {
  const el = document.getElementById(id);
  const text = el.textContent;
  copyToClipboard(text);
}

function toggleSecret() {
  const input = document.getElementById('cfg-appsecret');
  const eye = document.getElementById('eye-toggle');
  if (input.type === 'password') {
    input.type = 'text';
    eye.textContent = '👁️🗨️';
  } else {
    input.type = 'password';
    eye.textContent = '👁️';
  }
}

function updateQrcodeDisplay(url) {
  const display = document.getElementById('qrcode-display');
  const img = document.getElementById('qrcode-img');
  if (!display || !img) return;
  if (url) {
    img.src = `/api/proxy/image?url=${encodeURIComponent(url)}`;
    display.style.display = 'flex';
  } else {
    display.style.display = 'none';
  }
}

async function saveConfigForm() {
  const appid = document.getElementById('cfg-appid').value.trim();
  const appsecret = document.getElementById('cfg-appsecret').value.trim();
  const token = document.getElementById('cfg-token').value.trim();
  const qrcode_url = document.getElementById('cfg-qrcode-url').value.trim();
  if (!appid || !token) { showToast('AppID 和 Token 不能为空', 'error'); return; }
  const body = { appid, token };
  if (appsecret) body.appsecret = appsecret;
  if (qrcode_url) body.qrcode_url = qrcode_url;
  const r = await saveConfig(body);
  if (r.ok) { showToast('配置已保存，Token 缓存已清除'); checkStatus(); updateQrcodeDisplay(qrcode_url); }
  else showToast('保存失败', 'error');
}

async function checkToken() {
  const box = document.getElementById('token-result');
  box.textContent = '获取中...';
  try {
    const r = await getTokenStatus();
    box.textContent = `access_token: ${r.access_token}\n剩余有效期: ${r.expires_in} 秒`;
  } catch (e) {
    box.textContent = '获取失败，请检查 AppID/AppSecret 配置是否正确';
  }
}

// ─── URL 复制 ───────────────────────────────────────────────────────
function copyWxUrl() {
  const text = document.getElementById('wx-url').textContent;
  copyToClipboard(text);
}

// ─── API 调试（Apifox 风格）────────────────────────────────────────
const API_CATEGORIES = {
  "basic": "基础接口", "openapi_mgmt": "openApi管理", "menu": "自定义菜单",
  "message": "消息与订阅", "customer_service": "客服消息", "material": "素材管理",
  "draft": "草稿管理", "comment": "留言管理", "publish": "发布能力",
  "user": "用户管理", "qrcode": "二维码/短链", "datacube": "数据统计",
  "web_dev": "网页开发", "ai": "智能接口", "store": "微信门店",
  "invoice": "微信发票", "nontax": "非税缴费", "marketcode": "一物一码",
  "medical": "就医助手"
};

let apiSpecData = null;   // openapi.json 完整数据
let apiLastReq = null;    // 上次请求信息，用于重发
let apiHistory = [];       // 请求历史 [{method, url, status, time, size, body, headers, params}]

async function initApiDebug() {
  if (apiSpecData) { buildApiTree(); return; }
  try {
    const r = await fetch('/openapi.json');
    apiSpecData = await r.json();
    buildApiTree();
    apiHistory = safeJsonParse(localStorage.getItem('api_history') || '[]') || [];
    renderHistory();
  } catch (e) {
    document.getElementById('api-tree').innerHTML = '<div class="empty">加载 API 列表失败</div>';
  }
}

function buildApiTree(filter = '') {
  const paths = apiSpecData?.paths || {};
  const tree = {};
  // 按 category 分组
  for (const [path, ops] of Object.entries(paths)) {
    const method = ops.get ? 'GET' : ops.post ? 'POST' : ops.put ? 'PUT' : 'DELETE';
    const summary = (ops.get || ops.post || ops.put || ops.delete || {}).summary || '';
    const catKey = Object.keys(API_CATEGORIES).find(k => path.startsWith(`/api/${k}/`)) || 'other';
    if (!tree[catKey]) tree[catKey] = [];
    tree[catKey].push({ method, path, summary });
  }

  const filterLower = filter.toLowerCase();
  const html = Object.entries(API_CATEGORIES).map(([key, label]) => {
    const eps = (tree[key] || []).filter(ep =>
      !filterLower || ep.path.toLowerCase().includes(filterLower) || ep.summary.includes(filter)
    );
    if (!eps.length) return '';
    // filter 时自动展开匹配的组
    const collapsed = filter ? '' : 'collapsed';
    const listClass = filter ? '' : 'collapsed';
    return `<div class="api-cat-group" data-cat="${key}">
      <div class="api-cat-toggle ${collapsed}" onclick="toggleCat(this)">
        <span class="arrow">▼</span>
        <span>${label}</span>
        <span class="cat-badge">${eps.length}</span>
      </div>
      <div class="api-endpoint-list ${listClass}">
        ${eps.map(ep => `
          <div class="api-ep-item" data-method="${ep.method}" data-path="${ep.path}" data-summary="${ep.summary}"
               onclick="selectEndpoint('${ep.method}','${encodeURIComponent(ep.path)}','${encodeURIComponent(ep.summary)}', this)">
            <span class="ep-method ${ep.method.toLowerCase()}">${ep.method}</span>
            <span class="ep-path" title="${ep.path}">${ep.path}</span>
          </div>`).join('')}
      </div>
    </div>`;
  }).join('');
  document.getElementById('api-tree').innerHTML = html || '<div class="empty" style="padding:24px;">无匹配接口</div>';

  // 恢复选中状态
  if (apiLastReq) {
    const activeEl = document.querySelector(`.api-ep-item[data-path="${encodeURIComponent(apiLastReq.path)}"][data-method="${apiLastReq.method}"]`);
    if (activeEl) activeEl.classList.add('active');
  }
}

function filterApiTree() {
  const q = document.getElementById('api-search').value;
  buildApiTree(q);
}

function toggleCat(el) {
  el.classList.toggle('collapsed');
  el.nextElementSibling.classList.toggle('collapsed');
}

function selectEndpoint(method, path, summary, el) {
  path = decodeURIComponent(path);
  summary = decodeURIComponent(summary);

  // 高亮选中项
  document.querySelectorAll('.api-ep-item.active').forEach(e => e.classList.remove('active'));
  el.classList.add('active');

  // 显示编辑器，隐藏 placeholder
  document.getElementById('api-placeholder').style.display = 'none';
  document.getElementById('api-editor').style.display = 'flex';

  // 填充请求栏
  const methodSel = document.getElementById('api-req-method');
  methodSel.value = method;
  methodSel.className = 'api-method-select ' + method.toLowerCase();
  document.getElementById('api-req-url').value = path;

  // 清空 Body 和 Params
  document.getElementById('api-req-body-json').value = '';
  document.getElementById('params-tbody').innerHTML = '<tr><td><input placeholder="key"></td><td><input placeholder="value"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>';
  document.getElementById('headers-tbody').innerHTML = '<tr><td><input value="Content-Type"></td><td><input value="application/json"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>';

  // 根据路径中的参数预填 params
  if (path.includes('?')) {
    const [base, qs] = path.split('?');
    document.getElementById('api-req-url').value = base;
    const rows = qs.split('&').map(p => {
      const [k, v] = p.split('=');
      return `<tr><td><input value="${k}"></td><td><input value="${v||''}"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>`;
    }).join('');
    document.getElementById('params-tbody').innerHTML = rows;
  }

  // 预填 Body（POST/PUT 时从 openapi schema 取）
  if (method === 'POST' || method === 'PUT') {
    const pathObj = apiSpecData?.paths?.[path];
    if (pathObj) {
      const op = pathObj[method.toLowerCase()];
      if (op?.requestBody) {
        try {
          const schema = op.requestBody.content?.['application/json']?.schema;
          if (schema?.properties) {
            const example = {};
            Object.entries(schema.properties).forEach(([k, v]) => {
              if (v.example !== undefined) example[k] = v.example;
              else if (v.type === 'string') example[k] = '';
              else if (v.type === 'integer' || v.type === 'number') example[k] = 0;
              else if (v.type === 'boolean') example[k] = false;
              else if (v.type === 'array') example[k] = [];
              else if (v.type === 'object') example[k] = {};
              else example[k] = '';
            });
            document.getElementById('api-req-body-json').value = JSON.stringify(example, null, 2);
          }
        } catch (e) {}
      }
    }
  }

  // 重置响应区
  updateResponseDisplay(null);

  // 保存当前选择
  apiLastReq = { method, path, summary };
}

function onMethodChange() {
  const sel = document.getElementById('api-req-method');
  sel.className = 'api-method-select ' + sel.value.toLowerCase();
}

function switchReqTab(tab) {
  document.querySelectorAll('.api-req-tab').forEach(t => {
    t.classList.toggle('active', t.dataset.tab === tab);
  });
  document.querySelectorAll('.api-req-panel').forEach(p => {
    p.classList.toggle('active', p.id === 'panel-' + tab);
  });
}

function addKeyValRow(tbodyId) {
  const tbody = document.getElementById(tbodyId);
  const tr = document.createElement('tr');
  tr.innerHTML = '<td><input placeholder="key"></td><td><input placeholder="value"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td>';
  tbody.appendChild(tr);
  tr.querySelector('input').focus();
}

function formatJsonBody() {
  const ta = document.getElementById('api-req-body-json');
  try {
    const obj = JSON.parse(ta.value);
    ta.value = JSON.stringify(obj, null, 2);
    showToast('JSON 格式化成功');
  } catch (e) {
    showToast('JSON 格式错误，无法格式化', 'error');
  }
}

function collectKeyVals(tbodyId) {
  const rows = document.querySelectorAll(`#${tbodyId} tr`);
  const result = {};
  rows.forEach(row => {
    const inputs = row.querySelectorAll('input');
    if (inputs.length >= 2) {
      const key = inputs[0].value.trim();
      const val = inputs[1].value.trim();
      if (key) result[key] = val;
    }
  });
  return result;
}

async function sendApiRequest() {
  const method = document.getElementById('api-req-method').value;
  let url = document.getElementById('api-req-url').value.trim();
  if (!url) { showToast('请输入请求 URL', 'error'); return; }

  // 拼接 query params
  const params = collectKeyVals('params-tbody');
  const qs = new URLSearchParams(params).toString();
  if (qs) url += (url.includes('?') ? '&' : '?') + qs;

  // 收集 headers
  const headers = collectKeyVals('headers-tbody');

  // body
  let body = null;
  if (method === 'POST' || method === 'PUT') {
    const raw = document.getElementById('api-req-body-json').value.trim();
    if (raw) {
      try { body = JSON.stringify(JSON.parse(raw)); }
      catch (e) { showToast('Body JSON 格式错误', 'error'); return; }
    }
  }

  // UI 状态
  const btn = document.getElementById('api-send-btn');
  btn.disabled = true; btn.textContent = '发送中...';

  const startTime = performance.now();
  let statusCode, respBody, respHeaders;
  try {
    const fetchOpts = { method, headers };
    if (body) fetchOpts.body = body;
    const resp = await fetch(url, fetchOpts);
    statusCode = resp.status;
    const text = await resp.text();
    // eTag 检测
    const etag = document.getElementById('resp-body').dataset.etag;
    if (etag && text === document.getElementById('resp-body').textContent) {
      // 内容未变，不更新 UI（但更新耗时）
    }
    try { respBody = JSON.parse(text); }
    catch (e) { respBody = text; }
  } catch (e) {
    statusCode = 0;
    respBody = `Network Error: ${e.message}`;
  }

  const elapsed = Math.round(performance.now() - startTime);
  const size = new Blob([typeof respBody === 'string' ? respBody : JSON.stringify(respBody)]).size;

  // 更新响应显示
  updateResponseDisplay({ status: statusCode, body: respBody, time: elapsed, size });

  // 记录历史
  const histEntry = { method, url, status: statusCode, time: elapsed, size,
    bodyRaw: body, headers, params };
  apiHistory.unshift(histEntry);
  if (apiHistory.length > 50) apiHistory.length = 50;
  saveHistory();
  renderHistory();

  btn.disabled = false; btn.textContent = '▶ 发送';
}

function updateResponseDisplay(resp) {
  const dot = document.getElementById('resp-dot');
  const codeEl = document.getElementById('resp-status-code');
  const timeEl = document.getElementById('resp-time');
  const sizeEl = document.getElementById('resp-size');
  const bodyEl = document.getElementById('resp-body');
  const historyDiv = document.getElementById('api-history');

  if (!resp) {
    dot.className = 'status-dot';
    codeEl.textContent = '—';
    timeEl.textContent = '—';
    sizeEl.textContent = '—';
    bodyEl.textContent = '点击「发送」查看响应结果';
    bodyEl.className = 'api-resp-body empty-response';
    return;
  }

  dot.className = 'status-dot ' + (resp.status >= 200 && resp.status < 300 ? 'ok' : 'err');
  codeEl.textContent = resp.status || 'ERR';
  timeEl.textContent = resp.time + 'ms';
  sizeEl.textContent = resp.size > 1024 ? (resp.size/1024).toFixed(1) + 'KB' : resp.size + 'B';

  const bodyStr = typeof resp.body === 'string' ? resp.body : JSON.stringify(resp.body, null, 2);
  bodyEl.textContent = bodyStr;
  bodyEl.className = 'api-resp-body';
  bodyEl.dataset.etag = bodyStr.slice(0, 40);

  // 显示历史区
  historyDiv.style.display = 'block';
}

function saveHistory() {
  try { localStorage.setItem('api_history', JSON.stringify(apiHistory)); } catch(e) {}
}

function renderHistory() {
  const list = document.getElementById('api-history-list');
  const div = document.getElementById('api-history');
  if (!apiHistory.length) { div.style.display = 'none'; return; }
  div.style.display = 'block';
  list.innerHTML = apiHistory.slice(0, 20).map((h, i) => `
    <div class="api-history-item" onclick="replayRequest(${i})" title="${h.url}">
      <span class="hist-method ${h.method.toLowerCase()}">${h.method}</span>
      <span class="hist-url">${h.url}</span>
      <span class="hist-status ${h.status >= 200 && h.status < 300 ? 'ok' : 'err'}">${h.status || 'ERR'}</span>
      <span style="font-size:11px;color:#999;">${h.time}ms</span>
    </div>`).join('');
}

function replayRequest(idx) {
  const h = apiHistory[idx];
  if (!h) return;

  document.getElementById('api-placeholder').style.display = 'none';
  document.getElementById('api-editor').style.display = 'flex';

  const methodSel = document.getElementById('api-req-method');
  methodSel.value = h.method;
  methodSel.className = 'api-method-select ' + h.method.toLowerCase();

  // Parse URL: separate base and query
  const [base, qs] = h.url.split('?');
  document.getElementById('api-req-url').value = base;

  // Restore params
  if (qs) {
    const params = new URLSearchParams(qs);
    const rows = [];
    for (const [k, v] of params) {
      rows.push(`<tr><td><input value="${k.replace(/"/g,'&quot;')}"></td><td><input value="${v.replace(/"/g,'&quot;')}"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>`);
    }
    document.getElementById('params-tbody').innerHTML = rows.length ? rows.join('') : '<tr><td><input placeholder="key"></td><td><input placeholder="value"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>';
  }

  // Restore headers
  if (h.headers && Object.keys(h.headers).length) {
    const rows = Object.entries(h.headers).map(([k,v]) =>
      `<tr><td><input value="${k.replace(/"/g,'&quot;')}"></td><td><input value="${v.replace(/"/g,'&quot;')}"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td></tr>`
    ).join('');
    document.getElementById('headers-tbody').innerHTML = rows;
  }

  // Restore body
  if (h.bodyRaw) {
    try { document.getElementById('api-req-body-json').value = JSON.stringify(JSON.parse(h.bodyRaw), null, 2); }
    catch(e) { document.getElementById('api-req-body-json').value = h.bodyRaw || ''; }
  } else {
    document.getElementById('api-req-body-json').value = '';
  }

  updateResponseDisplay(null);
}

function switchReqTab(tab) {
  document.querySelectorAll('.api-req-tab').forEach(t => {
    t.classList.toggle('active', t.dataset.tab === tab);
  });
  document.querySelectorAll('.api-req-panel').forEach(p => {
    p.classList.toggle('active', p.id === 'panel-' + tab);
  });
}

function addKeyValRow(tbodyId) {
  const tbody = document.getElementById(tbodyId);
  const tr = document.createElement('tr');
  tr.innerHTML = '<td><input placeholder="key"></td><td><input placeholder="value"></td><td><input placeholder="描述"></td><td class="keyval-remove" onclick="this.parentElement.remove()">×</td>';
  tbody.appendChild(tr);
  tr.querySelector('input').focus();
}

function formatJsonBody() {
  const ta = document.getElementById('api-req-body-json');
  try {
    const obj = JSON.parse(ta.value);
    ta.value = JSON.stringify(obj, null, 2);
    showToast('JSON 格式化成功');
  } catch (e) {
    showToast('JSON 格式错误，无法格式化', 'error');
  }
}

function collectKeyVals(tbodyId) {
  const rows = document.querySelectorAll(`#${tbodyId} tr`);
  const result = {};
  rows.forEach(row => {
    const inputs = row.querySelectorAll('input');
    if (inputs.length >= 2) {
      const key = inputs[0].value.trim();
      const val = inputs[1].value.trim();
      if (key) result[key] = val;
    }
  });
  return result;
}

// 保留旧函数以向后兼容（API 调试 tab 仍可能在其他地方引用）
async function callApiEndpoint(method, path, rid) {
  const url = path;
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (method === 'POST' || method === 'PUT') opts.body = '{}';
  updateResponseDisplay(null);
  const start = performance.now();
  try {
    const r = await fetch(url, opts);
    const text = await r.text();
    let data;
    try { data = JSON.parse(text); } catch(e) { data = text; }
    updateResponseDisplay({ status: r.status, body: data, time: Math.round(performance.now()-start), size: new Blob([text]).size });
  } catch(e) {
    updateResponseDisplay({ status: 0, body: 'Error: ' + e.message, time: 0, size: 0 });
  }
}

// ─── 消息管理 Tab ──────────────────────────────────────────────────
async function loadMsgs() {
  const msgs = await getMessages(200);
  document.getElementById('msg-badge').textContent = msgs.length;
  const tbody = document.getElementById('msgs-table');
  if (!msgs.length) {
    tbody.innerHTML = '<tr><td colspan="7" class="empty">暂无消息记录</td></tr>';
    return;
  }
  tbody.innerHTML = msgs.map(m => {
    let contentPreview = '-';
    try {
      const d = safeJsonParse(m.content);
      if (d) contentPreview = Object.values(d).map(v => v?.value || '').filter(Boolean).join(' | ');
      contentPreview = truncate(contentPreview, 40);
    } catch (e) {}
    return `
      <tr class="${m.is_read ? '' : 'msg-unread'}">
        <td><input type="checkbox" class="msg-cb" value="${m.id}"></td>
        <td>${ts2str(m.created_at)}</td>
        <td class="openid" title="${m.openid}">${m.openid}</td>
        <td style="font-size:11px;max-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${m.template_id}</td>
        <td><span class="badge-status ${m.status==='success'?'ok':'fail'}">${m.status}</span></td>
        <td style="font-size:11px;color:#666;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${contentPreview.replace(/"/g,'&quot;')}">
          ${contentPreview}
        </td>
        <td style="text-align:center;font-size:11px;color:${m.is_read ? '#34c759' : '#ff9500'};">${m.is_read ? '已读' : '未读'}</td>
      </tr>`;
  }).join('');
  refreshUnreadBadge();
}

function toggleSelectAll() {
  const checked = document.getElementById('msg-select-all').checked;
  document.querySelectorAll('.msg-cb').forEach(cb => cb.checked = checked);
}

function getSelectedMsgIds() {
  return Array.from(document.querySelectorAll('.msg-cb:checked')).map(cb => parseInt(cb.value));
}

async function batchReadMsgs() {
  const ids = getSelectedMsgIds();
  if (!ids.length) { showToast('请先勾选消息', 'error'); return; }
  const r = await batchReadMessages(ids);
  if (r.errcode === 0) {
    showToast(`已将 ${r.affected} 条消息标记为已读`);
    loadMsgs();
  } else {
    showToast('操作失败', 'error');
  }
}

async function batchDeleteMsgs() {
  const ids = getSelectedMsgIds();
  if (!ids.length) { showToast('请先勾选消息', 'error'); return; }
  if (!confirm(`确定删除 ${ids.length} 条消息记录吗？此操作不可恢复`)) return;
  const r = await batchDeleteMessages(ids);
  if (r.errcode === 0) {
    showToast(`已删除 ${r.affected} 条消息`);
    loadMsgs();
  } else {
    showToast('操作失败', 'error');
  }
}

async function refreshUnreadBadge() {
  try {
    const r = await getUnreadCount();
    const badge = document.getElementById('nav-unread-badge');
    if (r.count > 0) {
      badge.style.display = 'inline';
      badge.textContent = r.count > 99 ? '99+' : r.count;
    } else {
      badge.style.display = 'none';
    }
  } catch (e) {}
}

// ─── 用户详情（独立页面） ─────────────────────────────────────────┬─
async function openFanDetail(openid) {
  // 切换到 fan-detail 页面（不通过 switchTab，因为 fan-detail 不在导航栏中）
  currentTab = 'fan-detail';
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.page').forEach(p => p.classList.toggle('active', p.id === 'page-fan-detail'));
  document.getElementById('fan-detail-body').innerHTML = '<div class="loading">加载中...</div>';

  try {
    const data = await getFanDetail(openid);
    const fan = data.fan;
    const msgs = data.messages || [];

    let html = `
      <!-- 用户信息头部 -->
      <div class="fan-header">
        <div class="fan-avatar">${(fan.nickname || '?')[0]}</div>
        <div>
          <div class="fan-name">${fan.nickname || '未设置昵称'}</div>
          <div class="fan-openid">${fan.openid}</div>
        </div>
        <div class="fan-meta">
          <div class="fan-meta-item">
            <span class="meta-label">状态</span>
            <span class="badge-sub ${fan.subscribed?'yes':'no'}">${fan.subscribed?'已关注':'已取关'}</span>
          </div>
          <div class="fan-meta-item">
            <span class="meta-label">关注时间</span>
            <span>${ts2str(fan.created_at)}</span>
          </div>
          <div class="fan-meta-item">
            <span class="meta-label">消息数</span>
            <span>${msgs.length}</span>
          </div>
        </div>
      </div>

      <!-- 消息记录 -->
      <div class="card" style="margin-top:20px;">
        <div class="card-header"><h3>消息记录</h3></div>
        <div class="card-body" style="padding:0;">
          <table>
            <thead><tr><th>时间</th><th>模板 ID</th><th>状态</th><th>参数详情</th></tr></thead>
            <tbody>`;

    if (!msgs.length) {
      html += '<tr><td colspan="4" class="empty">暂无消息记录</td></tr>';
    } else {
      msgs.forEach(m => {
        let paramsHtml = '';
        try {
          const data = safeJsonParse(m.content);
          if (data) {
            paramsHtml = '<div class="msg-params">';
            Object.entries(data).forEach(([k, v]) => {
              const val = typeof v === 'object' ? (v.value || JSON.stringify(v)) : v;
              paramsHtml += `<span class="param-chip"><span class="param-key">${k}</span><span class="param-val">${truncate(val+'', 30)}</span></span>`;
            });
            paramsHtml += '</div>';
          }
        } catch (e) {}
        html += `
          <tr class="${m.is_read ? '' : 'msg-unread'}">
            <td>${ts2str(m.created_at)}</td>
            <td style="font-size:11px;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${m.template_id}</td>
            <td><span class="badge-status ${m.status==='success'?'ok':'fail'}">${m.status}</span></td>
            <td>${paramsHtml || '<span style="color:#aaa;">-</span>'}</td>
          </tr>`;
      });
    }

    html += `</tbody></table></div></div>`;
    document.getElementById('fan-detail-body').innerHTML = html;
  } catch (e) {
    document.getElementById('fan-detail-body').innerHTML = '<div class="empty">加载失败</div>';
    showToast('加载用户详情失败', 'error');
  }
}

// ─── 默认模板引导 ─────────────────────────────────────────────────
async function renderTemplateGuide() {
  const sendPage = document.getElementById('page-send');
  // 移除旧的引导（如果有）
  const oldGuide = document.getElementById('tpl-guide-card');
  if (oldGuide) oldGuide.remove();

  try {
    const tplData = await getTemplateList();
    const tpls = tplData.data?.template_list || tplData.template_list || [];
    if (tpls.length > 0) return; // 已有模板，不显示引导

    const guideHtml = `
      <div class="card tpl-guide-card" id="tpl-guide-card">
        <div class="card-header" style="background:#fefce8;border-bottom:1px solid #fde68a;">
          <span style="font-size:18px;">📋</span>
          <h3 style="color:#92400e;">默认模板引导</h3>
        </div>
        <div class="card-body" style="background:#fffbeb;">
          <div class="guide-steps">
            <p style="margin-bottom:12px;color:#78350f;">系统检测到您还没有添加任何模板消息模板。请按以下步骤快速配置：</p>
            <ol style="margin-left:18px;line-height:2.2;">
              <li><strong>方式一（推荐）：</strong>在下方「创建测试模板 (Sandbox)」区域，点击「填入示例」再点击「创建测试模板」，系统将自动创建一个测试模板</li>
              <li><strong>方式二：</strong>前往 <a href="https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo" target="_blank">微信测试号后台</a> → 「模板消息接口」→ 添加模板后，复制模板 ID 回来使用</li>
              <li><strong>方式三：</strong>在下方「从模板库添加」输入模板编号（如 TM00015），一键从微信模板库添加</li>
            </ol>
            <div style="margin-top:12px;padding:10px 14px;background:#e8f5e9;border-radius:8px;font-size:13px;color:#2e7d32;">
              💡 <strong>提示：</strong>创建完成后，选择粉丝并填写 data 参数即可发送模板消息。
            </div>
          </div>
        </div>
      </div>`;

    // 插入到发送页面的最前面
    const sendContent = document.getElementById('page-send');
    sendContent.insertAdjacentHTML('afterbegin', guideHtml);
  } catch (e) {
    // 忽略错误
  }
}
document.addEventListener('DOMContentLoaded', () => {
  // 概览页回调地址：自动匹配当前访问协议
  const proto = window.location.protocol.replace(':', '');
  const host = window.location.hostname || 'cj.mylost.top';
  const urlEl = document.getElementById('wx-url');
  if (urlEl) urlEl.textContent = `${proto}://${host}/wx`;
  checkStatus();
  loadDashboard();
  refreshUnreadBadge();
  setInterval(checkStatus, 30000);
  setInterval(refreshUnreadBadge, 15000);
});
