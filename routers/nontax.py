"""微信非税缴费 Router - 10 endpoints"""

from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/nontax", tags=["微信非税缴费"])


@router.post("/queryfee")
async def queryfee(req: dict):
    data = await async_call("POST", "/nontax/queryfee", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/unifiedorder")
async def unifiedorder(req: dict):
    data = await async_call("POST", "/nontax/unifiedorder", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/downloadbill")
async def downloadbill(req: dict):
    data = await async_call("POST", "/nontax/downloadbill", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/notify-inconsistent")
async def notify_inconsistent(req: dict):
    data = await async_call("POST", "/nontax/notifyinconsistentorder", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/mock-notification")
async def mock_notification(req: dict):
    data = await async_call("POST", "/nontax/mocknotification", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/mock-queryfee")
async def mock_queryfee(req: dict):
    data = await async_call("POST", "/nontax/mockqueryfee", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/micropay")
async def micropay(req: dict):
    data = await async_call("POST", "/nontax/micropay", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/order-list")
async def order_list(req: dict):
    data = await async_call("POST", "/nontax/getorderlist", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/refund")
async def refund(req: dict):
    data = await async_call("POST", "/nontax/refund", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/order")
async def order(req: dict):
    data = await async_call("POST", "/nontax/getorder", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
