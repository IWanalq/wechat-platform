from fastapi import APIRouter
from pydantic import BaseModel
from core.wechat_client import async_call

router = APIRouter(prefix="/api/marketcode", tags=["微信一物一码"])


# ==================== 微信一物一码 ====================

@router.post("/apply")
async def marketcode_apply(req: dict):
    data = await async_call("POST", "/intp/marketcode/applycode", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/apply-query")
async def marketcode_apply_query(req: dict):
    data = await async_call("POST", "/intp/marketcode/applycodequery", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/download")
async def marketcode_download(req: dict):
    data = await async_call("POST", "/intp/marketcode/applycodedownload", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/active")
async def marketcode_active(req: dict):
    data = await async_call("POST", "/intp/marketcode/codeactive", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/active-query")
async def marketcode_active_query(req: dict):
    data = await async_call("POST", "/intp/marketcode/codeactivequery", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ticket-to-code")
async def marketcode_ticket_to_code(req: dict):
    data = await async_call("POST", "/intp/marketcode/tickettocode", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
