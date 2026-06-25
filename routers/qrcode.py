"""
服务号二维码 API
"""
from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/qrcode", tags=["服务号二维码"])

# ─── 扫二维码打开小程序 ──────────────────────────────────────────────────────────


@router.post("/jump-get")
async def qrcode_jump_get(req: dict):
    data = await async_call("POST", "/cgi-bin/wxopen/qrcodejumpget", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/jump-add")
async def qrcode_jump_add(req: dict):
    data = await async_call("POST", "/cgi-bin/wxopen/qrcodejumpadd", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/jump-publish")
async def qrcode_jump_publish(req: dict):
    data = await async_call("POST", "/cgi-bin/wxopen/qrcodejumppublish", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/jump-delete")
async def qrcode_jump_delete(req: dict):
    data = await async_call("POST", "/cgi-bin/wxopen/qrcodejumpdelete", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 带参二维码 ──────────────────────────────────────────────────────────────────


@router.post("/create")
async def qrcode_create(req: dict):
    data = await async_call("POST", "/cgi-bin/qrcode/create", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 长信息/短链 ─────────────────────────────────────────────────────────────────


@router.post("/shorten-gen")
async def shorten_gen(req: dict):
    data = await async_call("POST", "/cgi-bin/shorten/gen", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/shorten-fetch")
async def shorten_fetch(req: dict):
    data = await async_call("POST", "/cgi-bin/shorten/fetch", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
