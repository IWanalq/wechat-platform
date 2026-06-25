from fastapi import APIRouter
from pydantic import BaseModel
from core.wechat_client import async_call

router = APIRouter(prefix="/api/openapi", tags=["openApi管理"])


# ==================== openApi管理 ====================

@router.post("/clear-quota")
async def openapi_clear_quota(req: dict):
    data = await async_call("POST", "/cgi-bin/clear_quota", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/quota-get")
async def openapi_quota_get(req: dict):
    data = await async_call("POST", "/cgi-bin/openapi/quota/get", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/rid-get")
async def openapi_rid_get(req: dict):
    data = await async_call("POST", "/cgi-bin/openapi/rid/get", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/clear-quota-v2")
async def openapi_clear_quota_v2(req: dict):
    data = await async_call("POST", "/cgi-bin/clear_quota/v2", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/quota-clear")
async def openapi_quota_clear(req: dict):
    data = await async_call("POST", "/cgi-bin/openapi/quota/clear", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
