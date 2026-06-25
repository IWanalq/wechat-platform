"""
基础接口路由
- 获取接口调用凭据
- 获取稳定版接口调用凭据
- 网络通信检测
- 获取微信API服务器IP
- 获取微信推送服务器IP
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from core.wechat_client import async_call
from core.config import load_config

router = APIRouter(prefix="/api/basic", tags=["基础接口"])


# ─── 获取接口调用凭据 ──────────────────────────────────────────────────────────

@router.get("/token")
async def api_token():
    """获取接口调用凭据 (access_token)"""
    cfg = load_config()
    data = await async_call(
        "GET",
        "/cgi-bin/token",
        params={
            "grant_type": "client_credential",
            "appid": cfg["appid"],
            "secret": cfg["appsecret"],
        },
        use_token=False,
        retry_on_token_expired=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 获取稳定版接口调用凭据 ────────────────────────────────────────────────────

@router.get("/stable-token")
async def api_stable_token(force_refresh: bool = False):
    """获取稳定版接口调用凭据 (stable_token)"""
    cfg = load_config()
    data = await async_call(
        "POST",
        "/cgi-bin/stable_token",
        json_body={
            "grant_type": "client_credential",
            "appid": cfg["appid"],
            "secret": cfg["appsecret"],
            "force_refresh": force_refresh,
        },
        use_token=False,
        retry_on_token_expired=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 网络通信检测 ──────────────────────────────────────────────────────────────

class CallbackCheckRequest(BaseModel):
    """网络通信检测请求"""
    action: str = "all"  # all / dns / ping
    check_controller: Optional[str] = None
    check_interface: Optional[str] = None


@router.post("/callback-check")
async def api_callback_check(req: CallbackCheckRequest):
    """网络通信检测"""
    body = req.model_dump(exclude_none=True)
    data = await async_call("POST", "/cgi-bin/callback/check", json_body=body)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 获取微信API服务器IP ───────────────────────────────────────────────────────

@router.get("/api-domain-ip")
async def api_domain_ip():
    """获取微信API服务器IP地址"""
    data = await async_call("GET", "/cgi-bin/get_api_domain_ip")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 获取微信推送服务器IP ──────────────────────────────────────────────────────

@router.get("/callback-ip")
async def api_callback_ip():
    """获取微信推送服务器IP地址"""
    data = await async_call("GET", "/cgi-bin/getcallbackip")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
