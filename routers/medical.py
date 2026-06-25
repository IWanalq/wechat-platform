from fastapi import APIRouter
from pydantic import BaseModel
from core.wechat_client import async_call

router = APIRouter(prefix="/api/medical", tags=["微信就医助手"])


# ==================== 微信就医助手 ====================

@router.post("/send-msg")
async def medical_send_msg(req: dict):
    data = await async_call("POST", "/cityservice/sendchannelmsg", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
