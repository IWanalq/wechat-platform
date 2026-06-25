"""
网页开发 API
"""
import hashlib
import random
import string
import time

from fastapi import APIRouter, Query
from core.config import load_config
from core.wechat_client import async_call


router = APIRouter(prefix="/api/webdev", tags=["网页开发"])


# ─── 网页授权 ───────────────────────────────────────────────────────────────

@router.get("/oauth2-token")
async def oauth2_token(
    appid: str = Query(...),
    secret: str = Query(...),
    code: str = Query(...),
    grant_type: str = Query("authorization_code"),
):
    data = await async_call(
        "GET",
        "/sns/oauth2/access_token",
        params={
            "appid": appid,
            "secret": secret,
            "code": code,
            "grant_type": grant_type,
        },
        use_token=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/auth")
async def auth(
    access_token: str = Query(...),
    openid: str = Query(...),
):
    data = await async_call(
        "GET",
        "/sns/auth",
        params={
            "access_token": access_token,
            "openid": openid,
        },
        use_token=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/userinfo")
async def userinfo(
    access_token: str = Query(...),
    openid: str = Query(...),
    lang: str = Query("zh_CN"),
):
    data = await async_call(
        "GET",
        "/sns/userinfo",
        params={
            "access_token": access_token,
            "openid": openid,
            "lang": lang,
        },
        use_token=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/refresh-token")
async def refresh_token(
    appid: str = Query(...),
    grant_type: str = Query("refresh_token"),
    refresh_token: str = Query(...),
):
    data = await async_call(
        "GET",
        "/sns/oauth2/refresh_token",
        params={
            "appid": appid,
            "grant_type": grant_type,
            "refresh_token": refresh_token,
        },
        use_token=False,
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── JS-SDK ──────────────────────────────────────────────────────────────────

@router.get("/js-ticket")
async def js_ticket(
    type: str = Query("jsapi", alias="type"),
):
    data = await async_call(
        "GET",
        "/cgi-bin/ticket/getticket",
        params={"type": type},
    )
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/js-sign")
async def js_sign(body: dict):
    """
    JS-SDK 签名接口。
    请求体: {"url": "https://example.com/path"}
    返回: {appId, timestamp, nonceStr, signature}
    """
    url = body.get("url", "")
    if not url:
        return {"errcode": -1, "errmsg": "url is required"}

    nonce_str = body.get("noncestr") or "".join(
        random.choices(string.ascii_letters + string.digits, k=16)
    )
    timestamp = body.get("timestamp") or int(time.time())

    # 1. 获取 jsapi_ticket
    ticket_data = await async_call(
        "GET", "/cgi-bin/ticket/getticket", params={"type": "jsapi"}
    )
    if ticket_data.get("errcode", 0) != 0:
        return {
            "errcode": ticket_data.get("errcode"),
            "errmsg": ticket_data.get("errmsg", "get ticket failed"),
            "data": ticket_data,
        }

    jsapi_ticket = ticket_data["ticket"]

    # 2. 计算签名
    string1 = (
        f"jsapi_ticket={jsapi_ticket}"
        f"&noncestr={nonce_str}"
        f"&timestamp={timestamp}"
        f"&url={url}"
    )
    signature = hashlib.sha1(string1.encode("utf-8")).hexdigest()

    cfg = load_config()
    return {
        "errcode": 0,
        "errmsg": "ok",
        "data": {
            "appId": cfg.get("appid", ""),
            "timestamp": timestamp,
            "nonceStr": nonce_str,
            "signature": signature,
        },
    }
