#!/usr/bin/env python3
"""
微信平台 API 接口全面测试脚本
测试所有 19 个 Router 分类的接口
"""
import urllib.request
import urllib.parse
import json
import time

BASE_URL = "http://127.0.0.1:8080"

def call_api(method, path, params=None, json_body=None, headers=None):
    """调用 API 并返回结果"""
    url = f"{BASE_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    
    data = None
    req_headers = headers or {}
    if json_body:
        data = json.dumps(json_body).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            status = resp.status
            try:
                result = json.loads(body)
            except:
                result = {"raw": body[:200]}
            return status, result
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            result = json.loads(body)
        except:
            result = {"raw": body[:200]}
        return e.code, result
    except Exception as e:
        return 0, {"error": str(e)}

def print_result(category, endpoint, method, status, result, note=""):
    """打印测试结果"""
    errcode = result.get("errcode", "")
    errmsg = result.get("errmsg", "")
    
    # 判断状态
    if status == 200:
        if errcode == 0 or errcode == "":
            tag = "✅"
        elif errcode == 40001:
            tag = "⚠️  (Token未配置)"
        elif errcode == 48001:
            tag = "⚠️  (API未授权)"
        else:
            tag = f"⚠️  (errcode={errcode})"
    else:
        tag = f"❌ ({status})"
    
    print(f"  {tag} {method:6} {endpoint:45} errcode={errcode} {errmsg} {note}")

# ═══════════════════════════════════════════════════════════════════════
# 开始测试
# ═══════════════════════════════════════════════════════════════════════

print("=" * 80)
print("微信平台 API 接口测试")
print(f"目标: {BASE_URL}")
print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)

# ──────────────────────────────────────────────────────────────────────────
# 1. 基础接口 (basic)
# ──────────────────────────────────────────────────────────────────────────
print("\n【1/19】基础接口 (basic)")
print_result("basic", "/api/basic/token", "GET", *call_api("GET", "/api/basic/token"))

# ──────────────────────────────────────────────────────────────────────────
# 2. 消息与订阅 (message)
# ──────────────────────────────────────────────────────────────────────────
print("\n【2/19】消息与订阅 (message)")
print_result("message", "/api/message/template-list", "GET", *call_api("GET", "/api/message/template-list"))
print_result("message", "/api/message/template-schema", "GET", *call_api("GET", "/api/message/template-schema", params={"template_id": "test"}))
print_result("message", "/api/message/send-template", "POST", *call_api("POST", "/api/message/send-template", json_body={"touser": "test", "template_id": "test", "data": {}}))
print_result("message", "/api/message/messages", "GET", *call_api("GET", "/api/message/messages", params={"limit": 5}))
print_result("message", "/api/message/subscribe", "POST", *call_api("POST", "/api/message/subscribe", json_body={"touser": "test", "scene": "test", "title": "test"}))
print_result("message", "/api/message/mass-preview", "POST", *call_api("POST", "/api/message/mass-preview", json_body={"touser": "test", "msgtype": "text", "content": "test"}))
print_result("message", "/api/message/mass-get", "GET", *call_api("GET", "/api/message/mass-get", params={"msg_id": "test"}))
print_result("message", "/api/message/autoreply", "GET", *call_api("GET", "/api/message/autoreply"))

# ──────────────────────────────────────────────────────────────────────────
# 3. 用户管理 (user)
# ──────────────────────────────────────────────────────────────────────────
print("\n【3/19】用户管理 (user)")
print_result("user", "/api/user/info", "GET", *call_api("GET", "/api/user/info", params={"openid": "test"}))
print_result("user", "/api/user/list", "GET", *call_api("GET", "/api/user/list", params={"next_openid": ""}))
print_result("user", "/api/user/update-remark", "POST", *call_api("POST", "/api/user/update-remark", json_body={"openid": "test", "remark": "test"}))
print_result("user", "/api/user/black-list", "GET", *call_api("GET", "/api/user/black-list"))
print_result("user", "/api/user/tag-list", "GET", *call_api("GET", "/api/user/tag-list"))
print_result("user", "/api/user/tag-create", "POST", *call_api("POST", "/api/user/tag-create", json_body={"tag": {"name": "test", "id": 0}}))

# ──────────────────────────────────────────────────────────────────────────
# 4. 自定义菜单 (menu)
# ──────────────────────────────────────────────────────────────────────────
print("\n【4/19】自定义菜单 (menu)")
print_result("menu", "/api/menu/get", "GET", *call_api("GET", "/api/menu/get"))
print_result("menu", "/api/menu/create", "POST", *call_api("POST", "/api/menu/create", json_body={"button": []}))
print_result("menu", "/api/menu/delete", "POST", *call_api("POST", "/api/menu/delete"))
print_result("menu", "/api/menu/try-match", "GET", *call_api("GET", "/api/menu/try-match", params={"user_id": "test"}))

# ──────────────────────────────────────────────────────────────────────────
# 5. 素材管理 (material)
# ──────────────────────────────────────────────────────────────────────────
print("\n【5/19】素材管理 (material)")
print_result("material", "/api/material/count", "GET", *call_api("GET", "/api/material/count"))
print_result("material", "/api/material/batchget", "POST", *call_api("POST", "/api/material/batchget", json_body={"type": "news", "offset": 0, "count": 10}))
print_result("material", "/api/material/get", "POST", *call_api("POST", "/api/material/get", json_body={"media_id": "test"}))
print_result("material", "/api/material/del", "POST", *call_api("POST", "/api/material/del", json_body={"media_id": "test"}))
print_result("material", "/api/material/add-news", "POST", *call_api("POST", "/api/material/add-news", json_body={"articles": []}))
print_result("material", "/api/material/upload-img", "POST", *call_api("POST", "/api/material/upload-img"))

# ──────────────────────────────────────────────────────────────────────────
# 6. 草稿管理 (draft)
# ──────────────────────────────────────────────────────────────────────────
print("\n【6/19】草稿管理 (draft)")
print_result("draft", "/api/draft/batchget", "POST", *call_api("POST", "/api/draft/batchget", json_body={"offset": 0, "count": 10}))
print_result("draft", "/api/draft/add", "POST", *call_api("POST", "/api/draft/add", json_body={"articles": []}))
print_result("draft", "/api/draft/get", "POST", *call_api("POST", "/api/draft/get", json_body={"media_id": "test", "index": 0}))
print_result("draft", "/api/draft/update", "POST", *call_api("POST", "/api/draft/update", json_body={"media_id": "test", "index": 0, "articles": []}))
print_result("draft", "/api/draft/delete", "POST", *call_api("POST", "/api/draft/delete", json_body={"media_id": "test"}))
print_result("draft", "/api/draft/count", "GET", *call_api("GET", "/api/draft/count"))

# ──────────────────────────────────────────────────────────────────────────
# 7. 发布能力 (publish)
# ──────────────────────────────────────────────────────────────────────────
print("\n【7/19】发布能力 (publish)")
print_result("publish", "/api/publish/get", "POST", *call_api("POST", "/api/publish/get", json_body={"publish_id": "test"}))
print_result("publish", "/api/publish/delete", "POST", *call_api("POST", "/api/publish/delete", json_body={"article_id": "test", "index": 0}))
print_result("publish", "/api/publish/get-article", "POST", *call_api("POST", "/api/publish/get-article", json_body={"article_id": "test"}))
print_result("publish", "/api/publish/get-article-video", "POST", *call_api("POST", "/api/publish/get-article-video", json_body={"article_url": "test"}))
print_result("publish", "/api/publish/batchget", "POST", *call_api("POST", "/api/publish/batchget", json_body={"offset": 0, "count": 10, "no_content": 0}))

# ──────────────────────────────────────────────────────────────────────────
# 8. 客服消息 (customer-service)
# ──────────────────────────────────────────────────────────────────────────
print("\n【8/19】客服消息 (customer-service)")
print_result("cs", "/api/customer-service/send", "POST", *call_api("POST", "/api/customer-service/send", json_body={"touser": "test", "msgtype": "text", "text": {"content": "test"}}))
print_result("cs", "/api/customer-service/get-kf-list", "GET", *call_api("GET", "/api/customer-service/get-kf-list"))
print_result("cs", "/api/customer-service/get-kf-msg-list", "GET", *call_api("GET", "/api/customer-service/get-kf-msg-list", params={"starttime": 0, "endtime": 0, "msgid": 0, "number": 10}))
print_result("cs", "/api/customer-service/get-kf-msg-hour", "GET", *call_api("GET", "/api/customer-service/get-kf-msg-hour", params={"starttime": 0, "endtime": 0}))
print_result("cs", "/api/customer-service/get-kf-list", "GET", *call_api("GET", "/api/customer-service/get-kf-list"))

# ──────────────────────────────────────────────────────────────────────────
# 9. 留言管理 (comment)
# ──────────────────────────────────────────────────────────────────────────
print("\n【9/19】留言管理 (comment)")
print_result("comment", "/api/comment/open", "POST", *call_api("POST", "/api/comment/open", json_body={"msg_data_id": "test", "index": 0}))
print_result("comment", "/api/comment/list", "POST", *call_api("POST", "/api/comment/list", json_body={"msg_data_id": "test", "index": 0, "begin": 0, "count": 10, "type": 0}))
print_result("comment", "/api/comment/reply-add", "POST", *call_api("POST", "/api/comment/reply-add", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0, "content": "test"}))
print_result("comment", "/api/comment/delete", "POST", *call_api("POST", "/api/comment/delete", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))
print_result("comment", "/api/comment/markelect", "POST", *call_api("POST", "/api/comment/markelect", json_body={"msg_data_id": "test", "index": 0, "user_comment_id": 0}))

# ──────────────────────────────────────────────────────────────────────────
# 10. 数据统计 (datacube)
# ──────────────────────────────────────────────────────────────────────────
print("\n【10/19】数据统计 (datacube)")
print_result("datacube", "/api/datacube/get/usersummary", "POST", *call_api("POST", "/api/datacube/get-usersummary", json_body={"begin_date": "2024-01-01", "end_date": "2024-01-01"}))
print_result("datacube", "/api/datacube/get/usercumulate", "POST", *call_api("POST", "/api/datacube/get/usercumulate", json_body={"begin_date": "2024-01-01", "end_date": "2024-01-01"}))
print_result("datacube", "/api/datacube/get/articlesummary", "POST", *call_api("POST", "/api/datacube/get-articlesummary", json_body={"begin_date": "2024-01-01", "end_date": "2024-01-01"}))
print_result("datacube", "/api/datacube/get/interfacesummary", "POST", *call_api("POST", "/api/datacube/get-interfacesummary", json_body={"begin_date": "2024-01-01", "end_date": "2024-01-01"}))

# ──────────────────────────────────────────────────────────────────────────
# 11. 二维码/短链 (qrcode)
# ──────────────────────────────────────────────────────────────────────────
print("\n【11/19】二维码/短链 (qrcode)")
print_result("qrcode", "/api/qrcode/create-temp", "POST", *call_api("POST", "/api/qrcode/create-temp", json_body={"expire_seconds": 604800, "action_info": {"scene": {"scene_id": 1}}}))
print_result("qrcode", "/api/qrcode/create-perm", "POST", *call_api("POST", "/api/qrcode/create-perm", json_body={"action_info": {"scene": {"scene_str": "test"}}}))
print_result("qrcode", "/api/qrcode/shorturl", "POST", *call_api("POST", "/api/qrcode/shorturl", json_body={"action": "long2short", "long_url": "https://mp.weixin.qq.com"}))

# ──────────────────────────────────────────────────────────────────────────
# 12. 网页开发 (web-dev)
# ──────────────────────────────────────────────────────────────────────────
print("\n【12/19】网页开发 (web-dev)")
print_result("webdev", "/api/web-dev/get-oauth-url", "GET", *call_api("GET", "/api/web-dev/get-oauth-url", params={"redirect_uri": "http://localhost", "scope": "snsapi_base"}))
print_result("webdev", "/api/web-dev/oauth-callback", "GET", *call_api("GET", "/api/web-dev/oauth-callback", params={"code": "test"}))
print_result("webdev", "/api/web-dev/get-jsapi-ticket", "GET", *call_api("GET", "/api/web-dev/get-jsapi-ticket"))
print_result("webdev", "/api/web-dev/get-jsapi-sign", "GET", *call_api("GET", "/api/web-dev/get-jsapi-sign", params={"url": "http://localhost"}))

# ──────────────────────────────────────────────────────────────────────────
# 13. 智能接口 (ai)
# ──────────────────────────────────────────────────────────────────────────
print("\n【13/19】智能接口 (ai)")
print_result("ai", "/api/ai/translate", "POST", *call_api("POST", "/api/ai/translate", json_body={"lfrom": "zh", "lto": "en", "content": "测试"}))
print_result("ai", "/api/ai/semantic-retrieval", "POST", *call_api("POST", "/api/ai/semantic-retrieval", json_body={"query": "测试", "userid": "test"}))
print_result("ai", "/api/ai/ocr-idcard", "POST", *call_api("POST", "/api/ai/ocr-idcard", json_body={"image_url": "test"}))
print_result("ai", "/api/ai/voice-add-music", "POST", *call_api("POST", "/api/ai/voice-add-music", json_body={"media_id": "test", "title": "test", "description": "test"}))
print_result("ai", "/api/ai/voice-transcribe", "POST", *call_api("POST", "/api/ai/voice-transcribe", json_body={"media_id": "test"}))
print_result("ai", "/api/ai/asr", "POST", *call_api("POST", "/api/ai/asr", json_body={"media_id": "test", "format": "wam", "rate": 16000}))

# ──────────────────────────────────────────────────────────────────────────
# 14. openApi管理 (openapi-mgmt)
# ──────────────────────────────────────────────────────────────────────────
print("\n【14/19】openApi管理 (openapi-mgmt)")
print_result("openapi", "/api/openapi-mgmt/quota-get", "GET", *call_api("GET", "/api/openapi-mgmt/quota-get"))
print_result("openapi", "/api/openapi-mgmt/rid-get", "POST", *call_api("POST", "/api/openapi-mgmt/rid-get", json_body={"rid": "test"}))
print_result("openapi", "/api/openapi-mgmt/clear-quota", "POST", *call_api("POST", "/api/openapi-mgmt/clear-quota"))
print_result("openapi", "/api/openapi-mgmt/get-modal", "GET", *call_api("GET", "/api/openapi-mgmt/get-modal", params={"appid": "test"}))
print_result("openapi", "/api/openapi-mgmt/set-modal", "POST", *call_api("POST", "/api/openapi-mgmt/set-modal", json_body={"appid": "test", "is_invoking": False, "is_quota": False}))

# ──────────────────────────────────────────────────────────────────────────
# 15. 微信门店 (store)
# ──────────────────────────────────────────────────────────────────────────
print("\n【15/19】微信门店 (store)")
print_result("store", "/api/store/get-store-list", "GET", *call_api("GET", "/api/store/get-store-list"))
print_result("store", "/api/store/get-store-info", "GET", *call_api("GET", "/api/store/get-store-info", params={"poi_id": "test"}))
print_result("store", "/api/store/add-store", "POST", *call_api("POST", "/api/store/add-store", json_body={"business": {"base_info": {"name": "test"}}}))
print_result("store", "/api/store/update-store", "POST", *call_api("POST", "/api/store/update-store", json_body={"poi_id": "test", "business": {"base_info": {"name": "test"}}}))
print_result("store", "/api/store/del-store", "POST", *call_api("POST", "/api/store/del-store", json_body={"poi_id": "test"}))
print_result("store", "/api/store/get-district", "GET", *call_api("GET", "/api/store/get-district"))
print_result("store", "/api/store/get-category", "GET", *call_api("GET", "/api/store/get-category"))
print_result("store", "/api/store/get-store-custom-info", "GET", *call_api("GET", "/api/store/get-store-custom-info", params={"poi_id": "test"}))

# ──────────────────────────────────────────────────────────────────────────
# 16. 微信发票 (invoice)
# ──────────────────────────────────────────────────────────────────────────
print("\n【16/19】微信发票 (invoice)")
print_result("invoice", "/api/invoice/get-invoice-info", "POST", *call_api("POST", "/api/invoice/get-invoice-info", json_body={"card_id": "test", "encrypt_code": "test"}))
print_result("invoice", "/api/invoice/get-invoice-batch", "POST", *call_api("POST", "/api/invoice/get-invoice-batch", json_body={"item_list": [{"card_id": "test", "encrypt_code": "test"}]}))
print_result("invoice", "/api/invoice/update-invoice-status", "POST", *call_api("POST", "/api/invoice/update-invoice-status", json_body={"card_id": "test", "encrypt_code": "test", "reimburse_status": "INVOICE_REIMBURSE_INIT"}))
print_result("invoice", "/api/invoice/get-invoice-info", "POST", *call_api("POST", "/api/invoice/get-invoice-info", json_body={"card_id": "test", "encrypt_code": "test"}))
print_result("invoice", "/api/invoice/get-invoice-batch", "POST", *call_api("POST", "/api/invoice/get-invoice-batch", json_body={"item_list": []}))
print_result("invoice", "/api/invoice/get-invoice-url", "POST", *call_api("POST", "/api/invoice/get-invoice-url", json_body={"s_pappid": "test", "order_id": "test", "money": 100, "timestamp": 0}))
print_result("invoice", "/api/invoice/set-invoice-status", "POST", *call_api("POST", "/api/invoice/set-invoice-status", json_body={"status": "INVOICE_REIMBURSE_INIT"}))
print_result("invoice", "/api/invoice/get-invoice-status", "GET", *call_api("GET", "/api/invoice/get-invoice-status"))
print_result("invoice", "/api/invoice/get-invoice-reimburse", "POST", *call_api("POST", "/api/invoice/get-invoice-reimburse", json_body={"status": "INVOICE_REIMBURSE_INIT"}))

# ──────────────────────────────────────────────────────────────────────────
# 17. 非税缴费 (nontax)
# ──────────────────────────────────────────────────────────────────────────
print("\n【17/19】非税缴费 (nontax)")
print_result("nontax", "/api/nontax/get-bill-list", "POST", *call_api("POST", "/api/nontax/get-bill-list", json_body={"openid": "test", "bill_no": "test"}))
print_result("nontax", "/api/nontax/check-bill", "POST", *call_api("POST", "/api/nontax/check-bill", json_body={"openid": "test", "bill_no": "test"}))
print_result("nontax", "/api/nontax/get-order-status", "POST", *call_api("POST", "/api/nontax/get-order-status", json_body={"order_no": "test"}))
print_result("nontax", "/api/nontax/refund", "POST", *call_api("POST", "/api/nontax/refund", json_body={"order_no": "test", "refund_fee": 100}))
print_result("nontax", "/api/nontax/get-bill-info", "POST", *call_api("POST", "/api/nontax/get-bill-info", json_body={"bill_no": "test"}))

# ──────────────────────────────────────────────────────────────────────────
# 18. 一物一码 (marketcode)
# ──────────────────────────────────────────────────────────────────────────
print("\n【18/19】一物一码 (marketcode)")
print_result("marketcode", "/api/marketcode/create-code", "POST", *call_api("POST", "/api/marketcode/create-code", json_body={"code_type": "01", "scene": {"scene_id": 1}}))
print_result("marketcode", "/api/marketcode/get-code", "GET", *call_api("GET", "/api/marketcode/get-code", params={"code_id": "test"}))
print_result("marketcode", "/api/marketcode/update-code", "POST", *call_api("POST", "/api/marketcode/update-code", json_body={"code_id": "test", "status": 1}))
print_result("marketcode", "/api/marketcode/delete-code", "POST", *call_api("POST", "/api/marketcode/delete-code", json_body={"code_id": "test"}))

# ──────────────────────────────────────────────────────────────────────────
# 19. 就医助手 (medical)
# ──────────────────────────────────────────────────────────────────────────
print("\n【19/19】就医助手 (medical)")
print_result("medical", "/api/medical/get-hospital-list", "GET", *call_api("GET", "/api/medical/get-hospital-list"))
print_result("medical", "/api/medical/get-hospital-info", "GET", *call_api("GET", "/api/medical/get-hospital-info", params={"hospital_id": "test"}))
print_result("medical", "/api/medical/get-department-list", "GET", *call_api("GET", "/api/medical/get-department-list", params={"hospital_id": "test"}))
print_result("medical", "/api/medical/get-doctor-list", "GET", *call_api("GET", "/api/medical/get-doctor-list", params={"hospital_id": "test"}))

# ──────────────────────────────────────────────────────────────────────────
# 管理接口 (main.py)
# ──────────────────────────────────────────────────────────────────────────
print("\n【管理接口】main.py")
print_result("main", "/api/config", "GET", *call_api("GET", "/api/config"))
print_result("main", "/api/fans/count", "GET", *call_api("GET", "/api/fans/count"))
print_result("main", "/api/fans/list", "GET", *call_api("GET", "/api/fans/list"))
print_result("main", "/api/stats", "GET", *call_api("GET", "/api/stats"))
print_result("main", "/wx GET", "GET", *call_api("GET", "/wx", params={"echostr": "test", "signature": "test", "timestamp": "test", "nonce": "test"}))

# ═══════════════════════════════════════════════════════════════════════
# 统计
# ═══════════════════════════════════════════════════════════════════════
print("\n" + "=" * 80)
print("测试完成")
print("=" * 80)
