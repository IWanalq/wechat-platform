"""
基础消息与订阅通知路由
- 群发消息 (9 endpoints)
- 模板消息 (8 endpoints, 含3个已有逻辑保留)
- 订阅通知 (2 endpoints)
- 自动回复 (1 endpoint)
"""

import json
import re
import time
from typing import Optional

import httpx
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from core.wechat_client import async_call, get_access_token, WECHAT_API_BASE
from core.database import get_db
from core.config import load_config
from core.models import WechatResponse, TemplateMsgRequest, BatchSendRequest

router = APIRouter(prefix="/api/message", tags=["基础消息与订阅通知"])

# 模板缓存（从微信拉取后缓存，5 分钟过期）
_template_cache: dict = {"list": [], "updated_at": 0}


# ═══════════════════════════════════════════════════════════════════════════════
# 群发消息
# ═══════════════════════════════════════════════════════════════════════════════

class MassSendRequest(BaseModel):
    """根据 OpenID 群发消息请求"""
    touser: list[str]
    msgtype: str  # text / image / mpnews / mpvideo / voice / wxcard
    text: Optional[dict] = None
    image: Optional[dict] = None
    mpnews: Optional[dict] = None
    mpvideo: Optional[dict] = None
    voice: Optional[dict] = None
    wxcard: Optional[dict] = None
    client_msg_id: Optional[str] = None


@router.post("/mass-send")
async def api_mass_send(req: MassSendRequest):
    """根据 OpenID 列表群发消息"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/mass/send", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MassSendallRequest(BaseModel):
    """根据标签群发消息请求"""
    filter: dict  # {"is_to_all": false, "tag_id": 2}
    msgtype: str
    text: Optional[dict] = None
    image: Optional[dict] = None
    mpnews: Optional[dict] = None
    mpvideo: Optional[dict] = None
    voice: Optional[dict] = None
    wxcard: Optional[dict] = None
    send_ignore_reprint: Optional[int] = None


@router.post("/mass-sendall")
async def api_mass_sendall(req: MassSendallRequest):
    """根据标签群发消息"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/mass/sendall", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MassDeleteRequest(BaseModel):
    """删除群发消息请求"""
    msg_id: str
    article_idx: Optional[int] = None


@router.post("/mass-delete")
async def api_mass_delete(req: MassDeleteRequest):
    """删除群发消息"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/mass/delete", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MassPreviewRequest(BaseModel):
    """预览群发消息请求"""
    touser: Optional[str] = None
    towxname: Optional[str] = None
    msgtype: str
    text: Optional[dict] = None
    image: Optional[dict] = None
    mpnews: Optional[dict] = None
    mpvideo: Optional[dict] = None
    voice: Optional[dict] = None
    wxcard: Optional[dict] = None


@router.post("/mass-preview")
async def api_mass_preview(req: MassPreviewRequest):
    """预览群发消息"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/mass/preview", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MassGetRequest(BaseModel):
    """查询群发消息发送状态请求"""
    msg_id: str


@router.post("/mass-get")
async def api_mass_get(req: MassGetRequest):
    """查询群发消息发送状态"""
    data = await async_call("POST", "/cgi-bin/message/mass/get", json_body={"msg_id": req.msg_id})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/mass-speed-get")
async def api_mass_speed_get():
    """获取群发速度"""
    data = await async_call("GET", "/cgi-bin/message/mass/speed/get")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MassSpeedSetRequest(BaseModel):
    """设置群发速度请求"""
    speed: int  # 0-4


@router.post("/mass-speed-set")
async def api_mass_speed_set(req: MassSpeedSetRequest):
    """设置群发速度"""
    data = await async_call("POST", "/cgi-bin/message/mass/speed/set", json_body={"speed": req.speed})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/uploadimg")
async def api_uploadimg(file: UploadFile = File(...)):
    """上传图文消息内的图片获取 URL（用于群发图文中的图片，返回 URL 而非 media_id）"""
    token = await get_access_token()
    url = f"{WECHAT_API_BASE}/cgi-bin/media/uploadimg?access_token={token}"
    content = await file.read()
    async with httpx.AsyncClient() as client:
        r = await client.post(
            url,
            files={"media": (file.filename, content, file.content_type or "application/octet-stream")},
            timeout=15,
        )
        data = r.json()
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class UploadNewsArticle(BaseModel):
    """图文消息单篇文章"""
    thumb_media_id: str
    author: Optional[str] = ""
    title: str
    content_source_url: Optional[str] = ""
    content: str
    digest: Optional[str] = ""
    show_cover_pic: Optional[int] = 1
    need_open_comment: Optional[int] = 0
    only_fans_can_comment: Optional[int] = 0


class UploadNewsRequest(BaseModel):
    """上传图文消息素材请求"""
    articles: list[UploadNewsArticle]


@router.post("/uploadnews")
async def api_uploadnews(req: UploadNewsRequest):
    """上传图文消息素材"""
    body = {"articles": [a.model_dump(exclude_none=True) for a in req.articles]}
    data = await async_call("POST", "/cgi-bin/media/uploadnews", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════════════════════
# 模板消息
# ═══════════════════════════════════════════════════════════════════════════════

@router.post("/template-send")
async def api_template_send(req: TemplateMsgRequest):
    """
    向指定 OpenID 发送模板消息（写入 message_log 日志表）。
    data 格式示例:
    {"first": {"value": "您好", "color": "#173177"}, "keyword1": {"value": "测试"}, "remark": {"value": "感谢"}}
    """
    payload: dict = {
        "touser": req.openid,
        "template_id": req.template_id,
        "data": req.data,
    }
    if req.url:
        payload["url"] = req.url
    if req.miniprogram:
        payload["miniprogram"] = req.miniprogram
    if req.client_msg_id:
        payload["client_msg_id"] = req.client_msg_id

    data = await async_call("POST", "/cgi-bin/message/template/send", json_body=payload)

    # 记录发送日志
    status = "success" if data.get("errcode") == 0 else f"fail:{data.get('errmsg')}"
    conn = get_db()
    conn.execute(
        "INSERT INTO message_log (openid, template_id, content, status) VALUES (?,?,?,?)",
        (req.openid, req.template_id, json.dumps(req.data, ensure_ascii=False), status),
    )
    conn.commit()
    conn.close()

    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/template-broadcast")
async def api_template_broadcast(req: BatchSendRequest):
    """
    群发模板消息给所有已订阅粉丝。
    从 fans 表查询 subscribed=1 的 OpenID，逐条发送并记录日志。
    """
    conn = get_db()
    fans = conn.execute("SELECT openid FROM fans WHERE subscribed=1").fetchall()
    conn.close()

    results = []
    for fan in fans:
        openid = fan["openid"]
        payload: dict = {
            "touser": openid,
            "template_id": req.template_id,
            "data": req.data,
        }
        if req.url:
            payload["url"] = req.url

        data = await async_call("POST", "/cgi-bin/message/template/send", json_body=payload)
        status = "success" if data.get("errcode") == 0 else f"fail:{data.get('errmsg')}"

        conn2 = get_db()
        conn2.execute(
            "INSERT INTO message_log (openid, template_id, content, status) VALUES (?,?,?,?)",
            (openid, req.template_id, json.dumps(req.data, ensure_ascii=False), status),
        )
        conn2.commit()
        conn2.close()
        results.append({"openid": openid, "status": status, "raw": data})

    success_count = sum(1 for r in results if r["status"] == "success")
    return {"total": len(results), "success": success_count, "details": results}


@router.get("/template-list")
async def api_template_list(force_refresh: bool = False):
    """获取公众号已添加的模板列表（本地缓存 5 分钟，force_refresh=true 强制刷新）"""
    now = time.time()
    if not force_refresh and _template_cache["list"] and (now - _template_cache["updated_at"] < 300):
        return {
            "errcode": 0,
            "errmsg": "ok",
            "data": {"template_list": _template_cache["list"]},
            "cached": True,
        }

    data = await async_call("GET", "/cgi-bin/template/get_all_private_template")
    if "template_list" in data:
        _template_cache["list"] = data["template_list"]
        _template_cache["updated_at"] = now

    return {
        "errcode": data.get("errcode", 0),
        "errmsg": data.get("errmsg", "ok"),
        "data": data,
        "cached": False,
    }


def _extract_template_keys(content: str) -> list[str]:
    """从模板 content 中提取 {{key.DATA}} 占位符"""
    return re.findall(r"\{\{(\w+\.DATA)\}\}", content)


@router.get("/template-schema")
async def api_template_schema(template_id: str):
    """
    根据 template_id 返回该模板的参数结构，方便构造 data JSON。
    从微信拉取模板列表并匹配，提取 content 中的 {{key.DATA}} 占位符。
    """
    data = await async_call("GET", "/cgi-bin/template/get_all_private_template")
    templates = data.get("template_list", [])
    tpl = next((t for t in templates if t["template_id"] == template_id), None)
    if not tpl:
        raise HTTPException(404, f"未找到模板 {template_id}")

    keys = _extract_template_keys(tpl.get("content", ""))
    return {
        "template_id": template_id,
        "title": tpl.get("title"),
        "content": tpl.get("content"),
        "example": tpl.get("example"),
        "primary_industry": tpl.get("primary_industry"),
        "deputy_industry": tpl.get("deputy_industry"),
        "keys": keys,
        "data_template": {k: {"value": ""} for k in keys},
    }


class TemplateAddRequest(BaseModel):
    """从模板库添加模板请求"""
    template_id_short: str


@router.post("/template-add")
async def api_template_add(req: TemplateAddRequest):
    """从模板库中添加模板到公众号"""
    data = await async_call(
        "POST",
        "/cgi-bin/template/api_add_template",
        json_body={"template_id_short": req.template_id_short},
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class TemplateDeleteRequest(BaseModel):
    """删除已添加模板请求"""
    template_id: str


@router.post("/template-delete")
async def api_template_delete(req: TemplateDeleteRequest):
    """删除公众号已添加的模板"""
    data = await async_call(
        "POST",
        "/cgi-bin/template/del_private_template",
        json_body={"template_id": req.template_id},
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/template-industry")
async def api_template_industry():
    """获取公众号所属行业"""
    data = await async_call("GET", "/cgi-bin/template/get_industry")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class TemplateSetIndustryRequest(BaseModel):
    """设置行业请求"""
    industry_id1: str
    industry_id2: str


@router.post("/template-set-industry")
async def api_template_set_industry(req: TemplateSetIndustryRequest):
    """设置公众号所属行业（每月可修改1次）"""
    data = await async_call(
        "POST",
        "/cgi-bin/template/api_set_industry",
        json_body={"industry_id1": req.industry_id1, "industry_id2": req.industry_id2},
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════════════════════
# Sandbox 模板（通过网页 Cookie 创建/删除测试模板）
# ═══════════════════════════════════════════════════════════════════════════════

class SandboxTemplateCreateRequest(BaseModel):
    """Sandbox 创建模板请求"""
    title: str          # 模板标题（固定文字，不含参数）
    content: str        # 模板内容（支持 {{keyword.DATA}} 参数）


class SandboxTemplateDeleteRequest(BaseModel):
    """Sandbox 删除模板请求"""
    template_id: str


SANDBOX_URL = "https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo"


def _build_sandbox_cookie() -> str:
    """从 config.json 构造 Cookie 字符串"""
    cfg = load_config()
    cookies = cfg.get("sandbox_cookies", {})
    parts = []
    for k, v in cookies.items():
        parts.append(f"{k}={v}")
    return "; ".join(parts)


@router.post("/sandbox-template-create")
async def api_sandbox_template_create(req: SandboxTemplateCreateRequest):
    """通过 Sandbox 网页接口创建测试模板（Cookie 鉴权）"""
    cookie = _build_sandbox_cookie()
    if not cookie:
        return {"errcode": -1, "errmsg": "未配置 sandbox_cookies，请在配置页填写"}

    headers = {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://mp.weixin.qq.com",
        "Referer": "https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo?action=showinfo&t=sandbox/index",
        "X-Requested-With": "XMLHttpRequest",
        "Cookie": cookie,
    }

    import urllib.parse
    data = (
        f"title={urllib.parse.quote(req.title)}"
        f"&content={urllib.parse.quote(req.content)}"
        f"&random=0.5"
        f"&action=addtmpl"
    )

    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(SANDBOX_URL, headers=headers, content=data)
        result = r.json()

    if "tmpl" in result:
        return {
            "errcode": 0,
            "errmsg": "ok",
            "data": {
                "template_id": result["tmpl"].get("tmpl_id"),
                "title": result["tmpl"].get("title"),
                "content": result["tmpl"].get("content"),
            },
        }
    # 尝试解析错误
    if isinstance(result, dict):
        return {"errcode": result.get("ret", -1), "errmsg": result.get("msg", str(result))}
    return {"errcode": -1, "errmsg": str(result)}


@router.post("/sandbox-template-delete")
async def api_sandbox_template_delete(req: SandboxTemplateDeleteRequest):
    """通过 Sandbox 网页接口删除测试模板（Cookie 鉴权）"""
    cookie = _build_sandbox_cookie()
    if not cookie:
        return {"errcode": -1, "errmsg": "未配置 sandbox_cookies，请在配置页填写"}

    headers = {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://mp.weixin.qq.com",
        "Referer": "https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo?action=showinfo&t=sandbox/index",
        "X-Requested-With": "XMLHttpRequest",
        "Cookie": cookie,
    }

    import urllib.parse
    data = (
        f"tmpl_id={urllib.parse.quote(req.template_id)}"
        f"&random=0.5"
        f"&action=deltmpl"
    )

    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(SANDBOX_URL, headers=headers, content=data)
        result = r.json()

    errcode = result.get("ret", 0) if isinstance(result, dict) else 0
    return {"errcode": errcode, "errmsg": result.get("msg", "ok") if isinstance(result, dict) else "ok", "data": result}


# ═══════════════════════════════════════════════════════════════════════════════
# 订阅通知
# ═══════════════════════════════════════════════════════════════════════════════

class SubscribeSendRequest(BaseModel):
    """订阅通知发送请求"""
    touser: str
    template_id: str
    page: Optional[str] = None
    miniprogram: Optional[dict] = None
    data: dict
    list_item: Optional[list] = None


@router.post("/subscribe-send")
async def api_subscribe_send(req: SubscribeSendRequest):
    """发送订阅通知（用户需已订阅该模板）"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/subscribe/bizsend", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class SubscribeOnceRequest(BaseModel):
    """一次性订阅消息发送请求"""
    touser: str
    template_id: str
    url: Optional[str] = None
    miniprogram: Optional[dict] = None
    data: dict
    client_msg_id: Optional[str] = None


@router.post("/subscribe-once")
async def api_subscribe_once(req: SubscribeOnceRequest):
    """发送一次性订阅消息"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/message/template/subscribe", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════════════════════
# 自动回复
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/autoreply")
async def api_autoreply():
    """获取公众号当前设置的自动回复规则"""
    data = await async_call("GET", "/cgi-bin/get_current_autoreply_info")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═════════════════════════════════════════════════════════════════════════════
# 消息管理（批量操作）
# ═════════════════════════════════════════════════════════════════════════════

class BatchReadRequest(BaseModel):
    """批量已读请求"""
    ids: list[int]


class BatchDeleteRequest(BaseModel):
    """批量删除请求"""
    ids: list[int]


@router.post("/batch-read")
async def api_batch_read(req: BatchReadRequest):
    """批量标记消息为已读"""
    if not req.ids:
        return {"errcode": -1, "errmsg": "ids 不能为空"}
    conn = get_db()
    placeholders = ",".join("?" * len(req.ids))
    conn.execute(
        f"UPDATE message_log SET is_read=1 WHERE id IN ({placeholders})",
        req.ids,
    )
    conn.commit()
    affected = conn.total_changes
    conn.close()
    return {"errcode": 0, "errmsg": "ok", "affected": affected}


@router.post("/batch-delete")
async def api_batch_delete(req: BatchDeleteRequest):
    """批量删除消息记录"""
    if not req.ids:
        return {"errcode": -1, "errmsg": "ids 不能为空"}
    conn = get_db()
    placeholders = ",".join("?" * len(req.ids))
    conn.execute(
        f"DELETE FROM message_log WHERE id IN ({placeholders})",
        req.ids,
    )
    conn.commit()
    affected = conn.total_changes
    conn.close()
    return {"errcode": 0, "errmsg": "ok", "affected": affected}


@router.get("/messages-unread-count")
async def api_messages_unread_count():
    """获取未读消息数量"""
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) FROM message_log WHERE is_read=0").fetchone()
    conn.close()
    return {"count": row[0]}


# ═════════════════════════════════════════════════════════════════════════════
# 消息记录（本地 DB）
# ═════════════════════════════════════════════════════════════════════════════

@router.get("/messages")
async def api_message_logs(limit: int = 100, openid: str = ""):
    """
    获取模板消息发送记录（从本地 message_log 表读取）。
    前端调用：/api/message/messages?limit=5 和 /api/message/messages?limit=100
    """
    conn = get_db()
    if openid:
        rows = conn.execute(
            "SELECT * FROM message_log WHERE openid=? ORDER BY created_at DESC LIMIT ?",
            (openid, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM message_log ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
