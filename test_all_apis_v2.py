#!/usr/bin/env python3
"""
微信平台 API 接口全面测试脚本 v2
路径完全对齐实际注册路由
"""
import urllib.request
import urllib.parse
import json
import time

BASE_URL = "http://127.0.0.1:8080"

def call_api(method, path, params=None, json_body=None):
    url = f"{BASE_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = None
    headers = {}
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            return e.code, json.loads(body)
        except:
            return e.code, {"raw": body[:150]}
    except Exception as e:
        return 0, {"error": str(e)}

def pf(category, method, path, status, result, note=""):
    """print result"""
    if isinstance(result, list):
        errcode = ""
        errmsg = f"(list {len(result)} items)"
    elif isinstance(result, dict):
        errcode = result.get("errcode", "")
        errmsg = result.get("errmsg", "")
    else:
        errcode = ""
        errmsg = str(result)[:50]

    if status == 200:
        if not errcode or errcode == 0:
            tag = "✅"
        elif errcode == 40001:
            tag = "🔑"   # Token 未配置（正常）
        elif errcode in (40013, 40125):
            tag = "🔑"   # appid/secret 错误（正常）
        elif errcode == 48001:
            tag = "🔒"   # 未授权（测试号正常）
        elif errcode == 41001:
            tag = "🔑"   # 缺少 access_token
        else:
            tag = f"⚠️  ({errcode})"
    elif status == 405:
        tag = "🚫"  # Method Not Allowed
    else:
        tag = f"❌ ({status})"

    code_str = f"code={errcode}" if errcode else ""
    print(f"  {tag} {method:6} {path:48} {code_str} {errmsg} {note}")

print("=" * 90)
print(f"微信平台 API 全面测试  |  {time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"目标: {BASE_URL}")
print("=" * 90)

# ════════════════════════════════════════════════════════════════
# 1. 基础接口 (basic)
# ════════════════════════════════════════════════════════════════
print("\n【1/19】基础接口 (basic)")
pf("basic", "GET",  "/api/basic/token",         *call_api("GET",  "/api/basic/token"))
pf("basic", "GET",  "/api/basic/stable-token",  *call_api("GET",  "/api/basic/stable-token"))
pf("basic", "GET",  "/api/basic/api-domain-ip", *call_api("GET",  "/api/basic/api-domain-ip"))
pf("basic", "GET",  "/api/basic/callback-ip",   *call_api("GET",  "/api/basic/callback-ip"))
pf("basic", "POST", "/api/basic/callback-check", *call_api("POST", "/api/basic/callback-check"))

# ════════════════════════════════════════════════════════════════
# 2. 消息与订阅 (message)
# ════════════════════════════════════════════════════════════════
print("\n【2/19】消息与订阅 (message)")
pf("msg", "GET",  "/api/message/template-list",       *call_api("GET",  "/api/message/template-list"))
pf("msg", "GET",  "/api/message/template-schema",     *call_api("GET",  "/api/message/template-schema", params={"template_id": "test"}))
pf("msg", "GET",  "/api/message/template-industry",   *call_api("GET",  "/api/message/template-industry"))
pf("msg", "GET",  "/api/message/autoreply",           *call_api("GET",  "/api/message/autoreply"))
pf("msg", "GET",  "/api/message/messages",             *call_api("GET",  "/api/message/messages", params={"limit": 5}))
pf("msg", "POST", "/api/message/template-send",        *call_api("POST", "/api/message/template-send", json_body={"touser": "test", "template_id": "test", "data": {}}))
pf("msg", "POST", "/api/message/template-broadcast",  *call_api("POST", "/api/message/template-broadcast", json_body={"tag_id": 0, "template_id": "test", "data": {}}))
pf("msg", "POST", "/api/message/template-set-industry",*call_api("POST", "/api/message/template-set-industry", json_body={"industry_id1": "1", "industry_id2": "4"}))
pf("msg", "POST", "/api/message/subscribe-send",      *call_api("POST", "/api/message/subscribe-send", json_body={"touser": "test", "template_id": "test", "data": {}}))
pf("msg", "POST", "/api/message/subscribe-once",      *call_api("POST", "/api/message/subscribe-once", json_body={"touser": "test", "scene": "test", "title": "test"}))
pf("msg", "POST", "/api/message/mass-send",           *call_api("POST", "/api/message/mass-send", json_body={"touser": ["test"], "msgtype": "text", "text": {"content": "test"}}))
pf("msg", "POST", "/api/message/mass-sendall",        *call_api("POST", "/api/message/mass-sendall", json_body={"filter": {}, "msgtype": "text", "text": {"content": "test"}}))
pf("msg", "POST", "/api/message/mass-preview",        *call_api("POST", "/api/message/mass-preview", json_body={"touser": "test", "msgtype": "text", "text": {"content": "test"}}))
pf("msg", "POST", "/api/message/mass-get",            *call_api("POST", "/api/message/mass-get", json_body={"msg_id": "test"}))
pf("msg", "GET",  "/api/message/mass-speed-get",      *call_api("GET",  "/api/message/mass-speed-get"))
pf("msg", "POST", "/api/message/mass-speed-set",      *call_api("POST", "/api/message/mass-speed-set", json_body={"speed": 0}))
pf("msg", "POST", "/api/message/uploadimg",           *call_api("POST", "/api/message/uploadimg"))
pf("msg", "POST", "/api/message/uploadnews",          *call_api("POST", "/api/message/uploadnews", json_body={"articles": []}))

# ════════════════════════════════════════════════════════════════
# 3. 用户管理 (user)
# ════════════════════════════════════════════════════════════════
print("\n【3/19】用户管理 (user)")
pf("user", "GET",  "/api/user/info",              *call_api("GET",  "/api/user/info", params={"openid": "test"}))
pf("user", "GET",  "/api/user/list",              *call_api("GET",  "/api/user/list", params={"next_openid": ""}))
pf("user", "GET",  "/api/user/fans",             *call_api("GET",  "/api/user/fans"))
pf("user", "GET",  "/api/user/fans-count",        *call_api("GET",  "/api/user/fans-count"))
pf("user", "GET",  "/api/user/tag-get",           *call_api("GET",  "/api/user/tag-get"))
pf("user", "GET",  "/api/user/tags-list",         *call_api("GET",  "/api/user/tags-list"))
pf("user", "POST", "/api/user/updateremark",       *call_api("POST", "/api/user/updateremark", json_body={"openid": "test", "remark": "test"}))
pf("user", "POST", "/api/user/batchget-info",      *call_api("POST", "/api/user/batchget-info", json_body={"user_list": [{"openid": "test", "lang": "zh_CN"}]}))
pf("user", "POST", "/api/user/blacklist",          *call_api("POST", "/api/user/blacklist", json_body={"openid": "test"}))
pf("user", "POST", "/api/user/getblacklist",       *call_api("POST", "/api/user/getblacklist", json_body={"begin_openid": ""}))
pf("user", "POST", "/api/user/unblacklist",        *call_api("POST", "/api/user/unblacklist", json_body={"openid": "test"}))
pf("user", "POST", "/api/user/tags-create",        *call_api("POST", "/api/user/tags-create", json_body={"tag": {"name": "test"}}))
pf("user", "POST", "/api/user/tags-update",        *call_api("POST", "/api/user/tags-update", json_body={"tag": {"id": 1, "name": "test"}}))
pf("user", "POST", "/api/user/tags-delete",        *call_api("POST", "/api/user/tags-delete", json_body={"tag": {"id": 1}}))
pf("user", "POST", "/api/user/tags-batch-tag",     *call_api("POST", "/api/user/tags-batch-tag", json_body={"openid_list": ["test"], "tagid": 1}))
pf("user", "POST", "/api/user/tags-batch-untag",   *call_api("POST", "/api/user/tags-batch-untag", json_body={"openid_list": ["test"], "tagid": 1}))
pf("user", "POST", "/api/user/tags-get-user-tags", *call_api("POST", "/api/user/tags-get-user-tags", json_body={"openid": "test"}))
pf("user", "POST", "/api/user/change-openid",      *call_api("POST", "/api/user/change-openid", json_body={"openid_list": ["test"], "to_appid": "test"}))

# ════════════════════════════════════════════════════════════════
# 4. 自定义菜单 (menu)
# ════════════════════════════════════════════════════════════════
print("\n【4/19】自定义菜单 (menu)")
pf("menu", "GET",  "/api/menu/get",             *call_api("GET",  "/api/menu/get"))
pf("menu", "GET",  "/api/menu/selfmenu-info",  *call_api("GET",  "/api/menu/selfmenu-info"))
pf("menu", "GET",  "/api/menu/delete",          *call_api("GET",  "/api/menu/delete"))
pf("menu", "POST", "/api/menu/create",          *call_api("POST", "/api/menu/create", json_body={"button": [{"type": "click", "name": "test", "key": "test"}]}))
pf("menu", "POST", "/api/menu/add-conditional", *call_api("POST", "/api/menu/add-conditional", json_body={"button": [], "matchrule": {}}))
pf("menu", "POST", "/api/menu/del-conditional",*call_api("POST", "/api/menu/del-conditional", json_body={"menuid": "test"}))
pf("menu", "POST", "/api/menu/trymatch",        *call_api("POST", "/api/menu/trymatch", json_body={"user_id": "test"}))

# ════════════════════════════════════════════════════════════════
# 5. 素材管理 (material)
# ════════════════════════════════════════════════════════════════
print("\n【5/19】素材管理 (material)")
pf("mat", "GET",  "/api/material/count",        *call_api("GET",  "/api/material/count"))
pf("mat", "GET",  "/api/material/get-temp",    *call_api("GET",  "/api/material/get-temp", params={"media_id": "test"}))
pf("mat", "POST", "/api/material/batchget",     *call_api("POST", "/api/material/batchget", json_body={"type": "news", "offset": 0, "count": 10}))
pf("mat", "POST", "/api/material/get",           *call_api("POST", "/api/material/get", json_body={"media_id": "test"}))
pf("mat", "POST", "/api/material/del",           *call_api("POST", "/api/material/del", json_body={"media_id": "test"}))
pf("mat", "POST", "/api/material/uploadimg",    *call_api("POST", "/api/material/uploadimg"))
pf("mat", "POST", "/api/material/upload-temp",  *call_api("POST", "/api/material/upload-temp"))
pf("mat", "POST", "/api/material/add",          *call_api("POST", "/api/material/add", json_body={"articles": [{"title": "test", "content": "test", "thumb_media_id": "test"}]}))

# ════════════════════════════════════════════════════════════════
# 6. 草稿管理 (draft)
# ════════════════════════════════════════════════════════════════
print("\n【6/19】草稿管理 (draft)")
pf("draft", "POST", "/api/draft/add",       *call_api("POST", "/api/draft/add", json_body={"articles": [{"title": "test", "content": "test", "thumb_media_id": "test"}]}))
pf("draft", "POST", "/api/draft/get",       *call_api("POST", "/api/draft/get", json_body={"media_id": "test", "index": 0}))
pf("draft", "POST", "/api/draft/update",   *call_api("POST", "/api/draft/update", json_body={"media_id": "test", "index": 0, "articles": [{"title": "test"}]}))
pf("draft", "POST", "/api/draft/delete",   *call_api("POST", "/api/draft/delete", json_body={"media_id": "test"}))
pf("draft", "POST", "/api/draft/count",    *call_api("POST", "/api/draft/count"))
pf("draft", "POST", "/api/draft/batchget", *call_api("POST", "/api/draft/batchget", json_body={"offset": 0, "count": 10}))
pf("draft", "POST", "/api/draft/switch",   *call_api("POST", "/api/draft/switch", json_body={"media_id": "test"}))
pf("draft", "POST", "/api/draft/product-card", *call_api("POST", "/api/draft/product-card", json_body={"articles": []}))

# ════════════════════════════════════════════════════════════════
# 7. 发布能力 (publish)
# ════════════════════════════════════════════════════════════════
print("\n【7/19】发布能力 (publish)")
pf("pub", "POST", "/api/publish/submit",   *call_api("POST", "/api/publish/submit", json_body={"media_id": "test"}))
pf("pub", "POST", "/api/publish/get",       *call_api("POST", "/api/publish/get", json_body={"publish_id": "test"}))
pf("pub", "POST", "/api/publish/getarticle",*call_api("POST", "/api/publish/getarticle", json_body={"article_id": "test"}))
pf("pub", "POST", "/api/publish/batchget",  *call_api("POST", "/api/publish/batchget", json_body={"offset": 0, "count": 10, "no_content": 0}))
pf("pub", "POST", "/api/publish/delete",   *call_api("POST", "/api/publish/delete", json_body={"article_id": "test", "index": 0}))

# ════════════════════════════════════════════════════════════════
# 8. 客服消息 (cs)
# ════════════════════════════════════════════════════════════════
print("\n【8/19】客服消息 (cs)")
pf("cs", "GET",  "/api/cs/kf-list",        *call_api("GET",  "/api/cs/kf-list"))
pf("cs", "GET",  "/api/cs/kf-online",      *call_api("GET",  "/api/cs/kf-online"))
pf("cs", "GET",  "/api/cs/session-get",    *call_api("GET",  "/api/cs/session-get", params={"openid": "test"}))
pf("cs", "GET",  "/api/cs/session-list",   *call_api("GET",  "/api/cs/session-list", params={"account": "test"}))
pf("cs", "GET",  "/api/cs/session-wait",   *call_api("GET",  "/api/cs/session-wait"))
pf("cs", "POST", "/api/cs/kf-add",         *call_api("POST", "/api/cs/kf-add", json_body={"kf_account": "test@test", "nickname": "test"}))
pf("cs", "POST", "/api/cs/kf-update",      *call_api("POST", "/api/cs/kf-update", json_body={"kf_account": "test@test", "nickname": "test"}))
pf("cs", "POST", "/api/cs/kf-del",         *call_api("POST", "/api/cs/kf-del", json_body={"kf_account": "test@test"}))
pf("cs", "POST", "/api/cs/kf-headimg",     *call_api("POST", "/api/cs/kf-headimg", json_body={"kf_account": "test@test"}))
pf("cs", "POST", "/api/cs/kf-invite",      *call_api("POST", "/api/cs/kf-invite", json_body={"kf_account": "test@test", "invite_wx": "test"}))
pf("cs", "POST", "/api/cs/session-create",  *call_api("POST", "/api/cs/session-create", json_body={"openid": "test", "kf_account": "test@test"}))
pf("cs", "POST", "/api/cs/session-close",   *call_api("POST", "/api/cs/session-close", json_body={"openid": "test", "kf_account": "test@test"}))
pf("cs", "POST", "/api/cs/msg-send",       *call_api("POST", "/api/cs/msg-send", json_body={"touser": "test", "msgtype": "text", "text": {"content": "test"}}))
pf("cs", "POST", "/api/cs/msg-typing",     *call_api("POST", "/api/cs/msg-typing", json_body={"touser": "test", "command": "Typing"}))
pf("cs", "POST", "/api/cs/msg-list",        *call_api("POST", "/api/cs/msg-list", json_body={"starttime": 0, "endtime": 0, "msgid": 0, "number": 10}))

# ════════════════════════════════════════════════════════════════
# 9. 留言管理 (comment)
# ════════════════════════════════════════════════════════════════
print("\n【9/19】留言管理 (comment)")
pf("cmt", "POST", "/api/comment/open",        *call_api("POST", "/api/comment/open", json_body={"msg_data_id": "test", "index": 0}))
pf("cmt", "POST", "/api/comment/close",       *call_api("POST", "/api/comment/close", json_body={"msg_data_id": "test", "index": 0}))
pf("cmt", "POST", "/api/comment/list",        *call_api("POST", "/api/comment/list", json_body={"msg_data_id": "test", "index": 0, "begin": 0, "count": 10, "type": 0}))
pf("cmt", "POST", "/api/comment/reply-add",   *call_api("POST", "/api/comment/reply-add", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0, "content": "test"}))
pf("cmt", "POST", "/api/comment/reply-delete",*call_api("POST", "/api/comment/reply-delete", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))
pf("cmt", "POST", "/api/comment/markelect",   *call_api("POST", "/api/comment/markelect", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))
pf("cmt", "POST", "/api/comment/unmarkelect", *call_api("POST", "/api/comment/unmarkelect", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))
pf("cmt", "POST", "/api/comment/delete",      *call_api("POST", "/api/comment/delete", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))

# ════════════════════════════════════════════════════════════════
# 10. 数据统计 (datacube)
# ════════════════════════════════════════════════════════════════
print("\n【10/19】数据统计 (datacube)")
DTF = {"begin_date": "2024-01-01", "end_date": "2024-01-01"}
pf("dtc", "POST", "/api/datacube/user-summary",          *call_api("POST", "/api/datacube/user-summary", json_body=DTF))
pf("dtc", "POST", "/api/datacube/user-cumulate",         *call_api("POST", "/api/datacube/user-cumulate", json_body=DTF))
pf("dtc", "POST", "/api/datacube/user-read",             *call_api("POST", "/api/datacube/user-read", json_body=DTF))
pf("dtc", "POST", "/api/datacube/user-read-hour",        *call_api("POST", "/api/datacube/user-read-hour", json_body=DTF))
pf("dtc", "POST", "/api/datacube/user-share",           *call_api("POST", "/api/datacube/user-share", json_body=DTF))
pf("dtc", "POST", "/api/datacube/user-share-hour",       *call_api("POST", "/api/datacube/user-share-hour", json_body=DTF))
pf("dtc", "POST", "/api/datacube/article-summary",       *call_api("POST", "/api/datacube/article-summary", json_body=DTF))
pf("dtc", "POST", "/api/datacube/article-total",         *call_api("POST", "/api/datacube/article-total", json_body=DTF))
pf("dtc", "POST", "/api/datacube/article-read",          *call_api("POST", "/api/datacube/article-read", json_body=DTF))
pf("dtc", "POST", "/api/datacube/article-share",         *call_api("POST", "/api/datacube/article-share", json_body=DTF))
pf("dtc", "POST", "/api/datacube/upstream-msg",         *call_api("POST", "/api/datacube/upstream-msg", json_body=DTF))
pf("dtc", "POST", "/api/datacube/upstream-msg-hour",    *call_api("POST", "/api/datacube/upstream-msg-hour", json_body=DTF))
pf("dtc", "POST", "/api/datacube/interface-summary",     *call_api("POST", "/api/datacube/interface-summary", json_body=DTF))
pf("dtc", "POST", "/api/datacube/interface-summary-hour",*call_api("POST", "/api/datacube/interface-summary-hour", json_body=DTF))

# ════════════════════════════════════════════════════════════════
# 11. 二维码/短链 (qrcode)
# ════════════════════════════════════════════════════════════════
print("\n【11/19】二维码/短链 (qrcode)")
pf("qr", "POST", "/api/qrcode/create",        *call_api("POST", "/api/qrcode/create", json_body={"expire_seconds": 604800, "action_info": {"scene": {"scene_id": 1}}}))
pf("qr", "POST", "/api/qrcode/shorten-gen", *call_api("POST", "/api/qrcode/shorten-gen", json_body={"long_url": "https://mp.weixin.qq.com"}))
pf("qr", "POST", "/api/qrcode/shorten-fetch",*call_api("POST", "/api/qrcode/shorten-fetch"))
pf("qr", "POST", "/api/qrcode/jump-add",     *call_api("POST", "/api/qrcode/jump-add", json_body={"url": "https://example.com"}))
pf("qr", "POST", "/api/qrcode/jump-delete",  *call_api("POST", "/api/qrcode/jump-delete", json_body={"url": "https://example.com"}))
pf("qr", "POST", "/api/qrcode/jump-get",     *call_api("POST", "/api/qrcode/jump-get"))
pf("qr", "POST", "/api/qrcode/jump-publish", *call_api("POST", "/api/qrcode/jump-publish", json_body={"url": "https://example.com"}))

# ════════════════════════════════════════════════════════════════
# 12. 网页开发 (webdev)
# ════════════════════════════════════════════════════════════════
print("\n【12/19】网页开发 (webdev)")
pf("wd", "GET",  "/api/webdev/auth",           *call_api("GET",  "/api/webdev/auth", params={"redirect_uri": "http://localhost", "scope": "snsapi_base"}))
pf("wd", "GET",  "/api/webdev/oauth2-token",   *call_api("GET",  "/api/webdev/oauth2-token", params={"code": "test"}))
pf("wd", "GET",  "/api/webdev/refresh-token",  *call_api("GET",  "/api/webdev/refresh-token", params={"refresh_token": "test"}))
pf("wd", "GET",  "/api/webdev/userinfo",       *call_api("GET",  "/api/webdev/userinfo", params={"access_token": "test", "openid": "test"}))
pf("wd", "GET",  "/api/webdev/js-ticket",      *call_api("GET",  "/api/webdev/js-ticket"))
pf("wd", "POST", "/api/webdev/js-sign",        *call_api("POST", "/api/webdev/js-sign", json_body={"url": "http://localhost"}))

# ════════════════════════════════════════════════════════════════
# 13. 智能接口 (ai)
# ════════════════════════════════════════════════════════════════
print("\n【13/19】智能接口 (ai)")
pf("ai", "POST", "/api/ai/translate",      *call_api("POST", "/api/ai/translate", json_body={"lfrom": "zh", "lto": "en", "content": "测试"}))
pf("ai", "POST", "/api/ai/ocr-idcard",    *call_api("POST", "/api/ai/ocr-idcard", json_body={"image_url": "test"}))
pf("ai", "POST", "/api/ai/ocr-bankcard",  *call_api("POST", "/api/ai/ocr-bankcard", json_body={"image_url": "test"}))
pf("ai", "POST", "/api/ai/ocr-comm",      *call_api("POST", "/api/ai/ocr-comm", json_body={"image_url": "test"}))
pf("ai", "POST", "/api/ai/img-crop",       *call_api("POST", "/api/ai/img-crop", json_body={"image_url": "test"}))
pf("ai", "POST", "/api/ai/img-qrcode",     *call_api("POST", "/api/ai/img-qrcode", json_body={"image_url": "test"}))
pf("ai", "POST", "/api/ai/voice-upload",   *call_api("POST", "/api/ai/voice-upload", json_body={"media_id": "test", "title": "test", "description": "test"}))
pf("ai", "POST", "/api/ai/voice-result",   *call_api("POST", "/api/ai/voice-result", json_body={"voice_id": "test"}))

# ════════════════════════════════════════════════════════════════
# 14. openApi管理 (openapi)
# ════════════════════════════════════════════════════════════════
print("\n【14/19】openApi管理 (openapi)")
pf("oapi", "POST", "/api/openapi/quota-get",      *call_api("POST", "/api/openapi/quota-get"))
pf("oapi", "POST", "/api/openapi/rid-get",        *call_api("POST", "/api/openapi/rid-get", json_body={"rid": "test"}))
pf("oapi", "POST", "/api/openapi/clear-quota",   *call_api("POST", "/api/openapi/clear-quota"))
pf("oapi", "POST", "/api/openapi/clear-quota-v2",*call_api("POST", "/api/openapi/clear-quota-v2"))
pf("oapi", "POST", "/api/openapi/quota-clear",   *call_api("POST", "/api/openapi/quota-clear"))

# ════════════════════════════════════════════════════════════════
# 15. 微信门店 (store)
# ════════════════════════════════════════════════════════════════
print("\n【15/19】微信门店 (store)")
pf("sto", "GET",  "/api/store/district",    *call_api("GET",  "/api/store/district"))
pf("sto", "POST", "/api/store/list",        *call_api("POST", "/api/store/list", json_body={"offset": 0, "limit": 10}))
pf("sto", "POST", "/api/store/info",       *call_api("POST", "/api/store/info", json_body={"poi_id": "test"}))
pf("sto", "POST", "/api/store/add",        *call_api("POST", "/api/store/add", json_body={"business": {"base_info": {"name": "test", "branch_name": "test", "address": "test", "telephone": "test", "categories": ["test"], "city": "test", "province": "test", "district": "test", "longitude": 0, "latitude": 0}}}))
pf("sto", "POST", "/api/store/update",     *call_api("POST", "/api/store/update", json_body={"poi_id": "test", "business": {"base_info": {"name": "test"}}}))
pf("sto", "POST", "/api/store/delete",     *call_api("POST", "/api/store/delete", json_body={"poi_id": "test"}))
pf("sto", "POST", "/api/store/search-map", *call_api("POST", "/api/store/search-map", json_body={"q": "test"}))
pf("sto", "POST", "/api/store/create-map", *call_api("POST", "/api/store/create-map", json_body={"q": "test"}))
pf("sto", "POST", "/api/store/merchant-category", *call_api("POST", "/api/store/merchant-category"))
pf("sto", "POST", "/api/store/apply-merchant",   *call_api("POST", "/api/store/apply-merchant", json_body={"name": "test"}))
pf("sto", "POST", "/api/store/merchant-audit",    *call_api("POST", "/api/store/merchant-audit", json_body={"merchant_id": "test"}))
pf("sto", "POST", "/api/store/modify-merchant",   *call_api("POST", "/api/store/modify-merchant", json_body={"name": "test"}))

# ════════════════════════════════════════════════════════════════
# 16. 微信发票 (invoice)
# ════════════════════════════════════════════════════════════════
print("\n【16/19】微信发票 (invoice)")
pf("inv", "GET",  "/api/invoice/ticket",              *call_api("GET",  "/api/invoice/ticket"))
pf("inv", "POST", "/api/invoice/auth-url",            *call_api("POST", "/api/invoice/auth-url", json_body={"s_pappid": "test", "order_id": "test"}))
pf("inv", "POST", "/api/invoice/auth-data",           *call_api("POST", "/api/invoice/auth-data", json_body={"s_pappid": "test", "order_id": "test"}))
pf("inv", "POST", "/api/invoice/insert-card",         *call_api("POST", "/api/invoice/insert-card", json_body={"card_id": "test", "encrypt_code": "test"}))
pf("inv", "POST", "/api/invoice/reimburse-batch",    *call_api("POST", "/api/invoice/reimburse-batch", json_body={"item_list": [{"card_id": "test", "encrypt_code": "test"}]}))
pf("inv", "POST", "/api/invoice/reimburse-status",    *call_api("POST", "/api/invoice/reimburse-status", json_body={"card_id": "test", "encrypt_code": "test", "reimburse_status": "INVOICE_REIMBURSE_INIT"}))
pf("inv", "POST", "/api/invoice/scan-title",         *call_api("POST", "/api/invoice/scan-title", json_body={"scan_text": "test"}))
pf("inv", "POST", "/api/invoice/select-title",       *call_api("POST", "/api/invoice/select-title", json_body={"title": "test"}))
pf("inv", "POST", "/api/invoice/title-url",          *call_api("POST", "/api/invoice/title-url", json_body={"title": "test", "tax_no": "test"}))
pf("inv", "POST", "/api/invoice/platform-url",       *call_api("POST", "/api/invoice/platform-url", json_body={"s_pappid": "test", "order_id": "test", "money": 100, "timestamp": int(time.time())}))
pf("inv", "POST", "/api/invoice/platform-pdf",       *call_api("POST", "/api/invoice/platform-pdf", json_body={"order_id": "test"}))
pf("inv", "POST", "/api/invoice/platform-card",       *call_api("POST", "/api/invoice/platform-card", json_body={"order_id": "test"}))
pf("inv", "POST", "/api/invoice/nontax-auth-url",    *call_api("POST", "/api/invoice/nontax-auth-url", json_body={"order_id": "test", "money": 100}))
pf("inv", "POST", "/api/invoice/nontax-card",        *call_api("POST", "/api/invoice/nontax-card", json_body={"order_id": "test"}))
pf("inv", "POST", "/api/invoice/reject",             *call_api("POST", "/api/invoice/reject", json_body={"reason": "test"}))
pf("inv", "POST", "/api/invoice/setbizattr",        *call_api("POST", "/api/invoice/setbizattr", json_body={"payee_name": "test", "payee_tax_no": "test"}))
pf("inv", "POST", "/api/invoice/platform-setpdf",    *call_api("POST", "/api/invoice/platform-setpdf", json_body={"order_id": "test", "pdf_url": "test"}))
pf("inv", "POST", "/api/invoice/platform-status",    *call_api("POST", "/api/invoice/platform-status", json_body={"order_id": "test"}))
pf("inv", "POST", "/api/invoice/reimburse-batch-info",*call_api("POST", "/api/invoice/reimburse-batch-info", json_body={"invoice_lst": [{"card_id": "test", "encrypt_code": "test"}]}))
pf("inv", "POST", "/api/invoice/reimburse-info",      *call_api("POST", "/api/invoice/reimburse-info", json_body={"card_id": "test", "encrypt_code": "test"}))

# ════════════════════════════════════════════════════════════════
# 17. 非税缴费 (nontax)
# ════════════════════════════════════════════════════════════════
print("\n【17/19】非税缴费 (nontax)")
pf("ntx", "POST", "/api/nontax/queryfee",          *call_api("POST", "/api/nontax/queryfee", json_body={"openid": "test", "bill_no": "test"}))
pf("ntx", "POST", "/api/nontax/order",             *call_api("POST", "/api/nontax/order", json_body={"openid": "test", "bill_no": "test", "money": 100}))
pf("ntx", "POST", "/api/nontax/unifiedorder",      *call_api("POST", "/api/nontax/unifiedorder", json_body={"openid": "test", "bill_no": "test", "money": 100}))
pf("ntx", "POST", "/api/nontax/micropay",         *call_api("POST", "/api/nontax/micropay", json_body={"openid": "test", "bill_no": "test", "money": 100}))
pf("ntx", "POST", "/api/nontax/refund",            *call_api("POST", "/api/nontax/refund", json_body={"order_no": "test", "refund_fee": 100}))
pf("ntx", "POST", "/api/nontax/order-list",         *call_api("POST", "/api/nontax/order-list", json_body={"openid": "test"}))
pf("ntx", "POST", "/api/nontax/downloadbill",      *call_api("POST", "/api/nontax/downloadbill", json_body={"bill_date": "20240101"}))
pf("ntx", "POST", "/api/nontax/mock-queryfee",    *call_api("POST", "/api/nontax/mock-queryfee", json_body={"bill_no": "test"}))
pf("ntx", "POST", "/api/nontax/mock-notification", *call_api("POST", "/api/nontax/mock-notification", json_body={"order_no": "test"}))
pf("ntx", "POST", "/api/nontax/notify-inconsistent", *call_api("POST", "/api/nontax/notify-inconsistent", json_body={"order_no": "test"}))

# ════════════════════════════════════════════════════════════════
# 18. 一物一码 (marketcode)
# ════════════════════════════════════════════════════════════════
print("\n【18/19】一物一码 (marketcode)")
pf("mc", "POST", "/api/marketcode/apply",         *call_api("POST", "/api/marketcode/apply", json_body={"code_type": "01", "scene": {"scene_id": 1}}))
pf("mc", "POST", "/api/marketcode/apply-query",   *call_api("POST", "/api/marketcode/apply-query", json_body={"apply_id": "test"}))
pf("mc", "POST", "/api/marketcode/active",        *call_api("POST", "/api/marketcode/active", json_body={"code_id": "test"}))
pf("mc", "POST", "/api/marketcode/active-query",  *call_api("POST", "/api/marketcode/active-query", json_body={"active_id": "test"}))
pf("mc", "POST", "/api/marketcode/download",      *call_api("POST", "/api/marketcode/download", json_body={"code_id": "test"}))
pf("mc", "POST", "/api/marketcode/ticket-to-code",*call_api("POST", "/api/marketcode/ticket-to-code", json_body={"ticket": "test"}))

# ════════════════════════════════════════════════════════════════
# 19. 就医助手 (medical)
# ════════════════════════════════════════════════════════════════
print("\n【19/19】就医助手 (medical)")
pf("med", "POST", "/api/medical/send-msg", *call_api("POST", "/api/medical/send-msg", json_body={"touser": "test", "msgtype": "text", "text": {"content": "test"}}))

# ════════════════════════════════════════════════════════════════
# 管理接口 (main.py)
# ════════════════════════════════════════════════════════════════
print("\n【管理接口】main.py")
pf("main", "GET",  "/",                     *call_api("GET",  "/"))
pf("main", "GET",  "/api/config",            *call_api("GET",  "/api/config"))
pf("main", "GET",  "/api/user/fans-count",   *call_api("GET",  "/api/user/fans-count"))
pf("main", "GET",  "/api/user/fans",         *call_api("GET",  "/api/user/fans"))
pf("main", "GET",  "/api/token",             *call_api("GET",  "/api/token"))
pf("main", "GET",  "/wx",                   *call_api("GET",  "/wx", params={"echostr": "test", "signature": "test", "timestamp": "1", "nonce": "1"}))
pf("main", "POST", "/api/config",            *call_api("POST", "/api/config", json_body={"appid": "test", "secret": "test", "token": "test"}))
pf("main", "POST", "/wx",                   *call_api("POST", "/wx"))  # empty body

# ════════════════════════════════════════════════════════════════
# 统计
# ════════════════════════════════════════════════════════════════
print("\n" + "=" * 90)
print("测试完成")
print("  ✅ = 200 OK（接口正常）")
print("  🔑 = Token/配置问题（填好 config.json 即可）")
print("  🔒 = 接口未授权（测试号不支持，正式服务号可用）")
print("  ⚠️  = 其他业务错误码")
print("  ❌ = 服务错误（需修复）")
print("  🚫 = 方法不允许（路由注册问题）")
print("=" * 90)
