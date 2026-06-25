"""
统一微信 API 客户端
- Access Token 自动获取/缓存/刷新
- 统一请求入口 async_call()
- 自动注入 access_token
- Token 过期自动重试
"""

import time
from typing import Optional, Tuple

import httpx
from fastapi import HTTPException

from .config import load_config

# ─── Token 缓存 ─────────────────────────────────────────────────────────
_token_cache = {"token": "", "expires_at": 0}

WECHAT_API_BASE = "https://api.weixin.qq.com"


async def get_access_token() -> Tuple[str, int, str]:
    """
    获取/刷新 Access Token（60 秒提前过期缓冲）。
    返回: (token_or_none, errcode, errmsg)
    """
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"] - 60:
        return _token_cache["token"], 0, ""

    cfg = load_config()
    url = f"{WECHAT_API_BASE}/cgi-bin/token"
    params = {
        "grant_type": "client_credential",
        "appid": cfg.get("appid", ""),
        "secret": cfg.get("appsecret", ""),
    }
    async with httpx.AsyncClient() as client:
        r = await client.get(url, params=params, timeout=10)
        data = r.json()

    if "access_token" not in data:
        errcode = data.get("errcode", -1)
        errmsg = data.get("errmsg", str(data))
        return None, errcode, errmsg

    _token_cache["token"] = data["access_token"]
    _token_cache["expires_at"] = now + data.get("expires_in", 7200)
    return _token_cache["token"], 0, ""


def clear_token_cache() -> None:
    """清空 token 缓存（配置更新后调用）"""
    _token_cache["token"] = ""
    _token_cache["expires_at"] = 0


# ─── 统一请求 ───────────────────────────────────────────────────────────────────

async def async_call(
    method: str,
    path: str,
    params: Optional[dict] = None,
    json_body: Optional[dict] = None,
    *,
    use_token: bool = True,
    retry_on_token_expired: bool = True,
    timeout: int = 15,
) -> dict:
    """
    统一微信 API 调用入口。

    返回: 微信 API 的 JSON 响应 dict（即使出错也返回 dict，不抛异常）
    """
    if params is None:
        params = {}

    # 1. 获取 token
    if use_token:
        token, errcode, errmsg = await get_access_token()
        if errcode != 0:
            return {"errcode": errcode, "errmsg": errmsg, "data": {}}
        params["access_token"] = token

    # 2. 发起请求
    url = f"{WECHAT_API_BASE}{path}"
    async with httpx.AsyncClient() as client:
        if method.upper() == "GET":
            r = await client.get(url, params=params, timeout=timeout)
        elif method.upper() == "POST":
            r = await client.post(url, params=params, json=json_body, timeout=timeout)
        else:
            return {"errcode": -1, "errmsg": f"不支持的 HTTP 方法: {method}", "data": {}}

        try:
            data = r.json()
        except Exception:
            return {"errcode": -1, "errmsg": f"解析响应失败: {r.status_code}", "data": {}}

    # 3. Token 过期自动重试
    if retry_on_token_expired and isinstance(data, dict) and data.get("errcode") == 40001:
        clear_token_cache()
        token, errcode, errmsg = await get_access_token()
        if errcode != 0:
            return {"errcode": errcode, "errmsg": errmsg, "data": {}}
        params["access_token"] = token

        async with httpx.AsyncClient() as client:
            if method.upper() == "GET":
                r = await client.get(url, params=params, timeout=timeout)
            else:
                r = await client.post(url, params=params, json=json_body, timeout=timeout)
            data = r.json()

    return data
