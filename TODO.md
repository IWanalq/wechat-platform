# 微信公众号测试平台 - TODO 清单

## 设计风格描述

### 整体风格：Apple Human Interface 风格后台
- 圆角卡片（border-radius: 12px）
- 背景色 #f5f5f7，卡片纯白 #ffffff
- 主色调 #0071e3（Apple 蓝）
- 系统字体栈（-apple-system, BlinkMacSystemFont, "Segoe UI"）

## TODO 列表

### ✅ 阶段 1：后端基础（已完成）
- [x] FastAPI 项目骨架搭建
- [x] SQLite 数据库初始化
- [x] 微信回调接口 `/wx`
- [x] Access Token 缓存机制
- [x] 19 个 Router 模块（190+ 端点）
- [x] 补充 `/api/message/messages` 端点

### ✅ 阶段 2：前端重构（已完成）
- [x] 提取 CSS 到 `static/css/style.css`
- [x] 创建 `static/js/utils.js`
- [x] 创建 `static/js/api.js`
- [x] 创建 `static/js/app.js`
- [x] 重写 `static/index.html`

### ⏳ 阶段 3：部署适配（待完成）
- [ ] 配置 `cj.mylost.top` 反代到本地 8080
- [ ] 测试微信回调

---
更新时间：2026-06-25 13:30
