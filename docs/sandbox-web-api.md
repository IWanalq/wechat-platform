# 微信测试号网页版接口参考

> 来源：`https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo`
> 这些都是测试号后台网页版的接口，通过 Cookie 鉴权，**不能从服务端直接调用**，仅作参考。

---

## 通用特征

- **域名**：`mp.weixin.qq.com/debug/cgi-bin/sandboxinfo`
- **认证**：Cookie（`cert` / `mobile` / `key` / `sig_login` / `wxuin`）
- **Content-Type**：`application/x-www-form-urlencoded; charset=UTF-8`
- **操作路由**：通过 `action` 参数区分，所有操作打到同一端点
- **随机参数**：`random=0.xxx` 前端防缓存

---

## 1. 删除模板

```
curl 'https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo' \
  -H 'content-type: application/x-www-form-urlencoded; charset=UTF-8' \
  -b 'cert=B8LeyMFn61qDimUTWtay9WF3KuIL9To6; mobile=oJBkBt0bf4gvyhlpGVUlovzPoUSU; key=msl6BQMLModZur6oKrr8xbvQYFCw2Nub; sig_login=h...; wxuin=82372106942707' \
  -H 'origin: https://mp.weixin.qq.com' \
  -H 'referer: https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo?action=showinfo&t=sandbox/index' \
  -H 'x-requested-with: XMLHttpRequest' \
  --data-raw 'tmpl_id=Q6SgwWY1O6ktMQW7czPgveT-l4-KkpHwG47KSUSbHsA&random=0.6416519518291767&action=deltmpl'
```

### 参数

| 参数 | 含义 |
|------|------|
| `action` | `deltmpl` |
| `tmpl_id` | 模板 ID（网页版用 `tmpl_id`，官方 API 用 `template_id`）|
| `random` | 防缓存随机数 |

### vs 官方 API

| | 网页版 | 官方 API |
|---|---|---|
| 端点 | `sandboxinfo?action=deltmpl` | `/cgi-bin/template/del_private_template` |
| 鉴权 | Cookie | `access_token` URL 参数 |
| 参数名 | `tmpl_id` | `template_id` |
| Content-Type | `form-urlencoded` | `application/json` |

---

## 2. 创建模板

```
curl 'https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo' \
  -H 'content-type: application/x-www-form-urlencoded; charset=UTF-8' \
  -b 'cert=...; mobile=...; key=...; sig_login=...; wxuin=...' \
  -H 'origin: https://mp.weixin.qq.com' \
  -H 'referer: https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo?action=showinfo&t=sandbox/index' \
  -H 'x-requested-with: XMLHttpRequest' \
  --data-raw 'title=%7B%7Bt.DATA%7D%7D&content=%7B%7Bmsg.DATA%7D%7D%0A%E6%97%B6%E9%97%B4%EF%BC%9A%7B%7Btime.DATA%7D%7D&random=0.6419568280791228&action=addtmpl'
```

### 参数

| 参数 | 含义 | 示例（解码后） |
|------|------|--------------|
| `action` | `addtmpl` | — |
| `title` | 模板标题 | `{{t.DATA}}` |
| `content` | 模板内容（支持换行 `%0A`） | `{{msg.DATA}}\n时间：{{time.DATA}}` |
| `random` | 防缓存随机数 | — |

### 参数格式规则

```text
{{keyword.DATA}}
```

- 以 `{{` 开头，以 `.DATA}}` 结尾
- `keyword` 自定义，在调用模板消息发送时匹配 `data` 中的 key
- 示例：`{{first.DATA}}` / `{{keyword1.DATA}}` / `{{remark.DATA}}`

### vs 官方 API

| | 网页版 | 官方 API |
|---|---|---|
| 端点 | `sandboxinfo?action=addtmpl` | `/cgi-bin/template/api_add_template` |
| 鉴权 | Cookie | `access_token` |
| 参数 | `title` + `content`（任意内容） | `template_id_short`（从模板库获取） |
| Content-Type | `form-urlencoded` | `application/json` |
| 内容限制 | ❌ 无限制，可任意自定义 | ✅ 必须从模板库获取，内容固定 |

> **关键区别**：网页版可以**随意写标题和内容**（仅测试号），官方 API 只能**从模板库添加已有模板**（测试号和正式号都支持）。

---

## 3. 所有已知 action

| action | 功能 | 关键参数 |
|--------|------|---------|
| `deltmpl` | 删除模板 | `tmpl_id` |
| `addtmpl` | 创建模板 | `title`, `content` |
| `showinfo` | 查看测试号信息 | `t=sandbox/index` |

---

## 注意事项

1. **Cookie 是浏览器绑定的**，服务端无法使用这些接口
2. **仅限测试号**（sandbox），正式号不能这样操作
3. 所有操作都必须携带 `x-requested-with: XMLHttpRequest` 头
4. `referer` 头后端可能有校验
