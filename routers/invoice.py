"""微信发票 Router - 20 endpoints"""

from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/invoice", tags=["微信发票"])

# 商户开票
@router.post("/setbizattr")
async def setbizattr(req: dict):
    data = await async_call("POST", "/card/invoice/setbizattr", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/auth-data")
async def auth_data(req: dict):
    data = await async_call("POST", "/card/invoice/getauthdata", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.get("/ticket")
async def ticket():
    data = await async_call("GET", "/cgi-bin/ticket/getticket", params={"type": "wx_card"})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/auth-url")
async def auth_url(req: dict):
    data = await async_call("POST", "/card/invoice/getauthurl", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/reject")
async def reject(req: dict):
    data = await async_call("POST", "/card/invoice/rejectinsert", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

# 开票平台
@router.post("/platform-url")
async def platform_url(req: dict):
    data = await async_call("POST", "/card/invoice/seturl", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/platform-pdf")
async def platform_pdf(req: dict):
    data = await async_call("POST", "/card/invoice/platform/getpdf", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/platform-status")
async def platform_status(req: dict):
    data = await async_call("POST", "/card/invoice/platform/updatestatus", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/platform-setpdf")
async def platform_setpdf(req: dict):
    data = await async_call("POST", "/card/invoice/platform/setpdf", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/platform-card")
async def platform_card(req: dict):
    data = await async_call("POST", "/card/invoice/platform/createcard", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/insert-card")
async def insert_card(req: dict):
    data = await async_call("POST", "/card/invoice/insert", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

# 发票报销
@router.post("/reimburse-info")
async def reimburse_info(req: dict):
    data = await async_call("POST", "/card/invoice/reimburse/getinvoiceinfo", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/reimburse-status")
async def reimburse_status(req: dict):
    data = await async_call("POST", "/card/invoice/reimburse/updateinvoicestatus", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/reimburse-batch")
async def reimburse_batch(req: dict):
    data = await async_call("POST", "/card/invoice/reimburse/updatestatusbatch", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/reimburse-batch-info")
async def reimburse_batch_info(req: dict):
    data = await async_call("POST", "/card/invoice/reimburse/getinvoicebatch", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

# 极速开发票
@router.post("/title-url")
async def title_url(req: dict):
    data = await async_call("POST", "/card/invoice/biz/getusertitleurl", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/select-title")
async def select_title(req: dict):
    data = await async_call("POST", "/card/invoice/biz/getselecttitleurl", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/scan-title")
async def scan_title(req: dict):
    data = await async_call("POST", "/card/invoice/scantitle", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

# 非税票据
@router.post("/nontax-auth-url")
async def nontax_auth_url(req: dict):
    data = await async_call("POST", "/nontax/getbillauthurl", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}

@router.post("/nontax-card")
async def nontax_card(req: dict):
    data = await async_call("POST", "/nontax/createbillcard", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
