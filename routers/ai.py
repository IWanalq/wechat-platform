"""
智能接口 API
"""
from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/ai", tags=["智能接口"])

# ─── AI开放 ──────────────────────────────────────────────────────────────────────


@router.post("/translate")
async def ai_translate(req: dict):
    data = await async_call("POST", "/cgi-bin/media/voice/translatecontent", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/voice-upload")
async def ai_voice_upload(req: dict):
    data = await async_call("POST", "/cgi-bin/media/voice/addvoicetorecofortext", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/voice-result")
async def ai_voice_result(req: dict):
    data = await async_call("POST", "/cgi-bin/media/voice/queryrecoresultfortext", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── ORC识别 ─────────────────────────────────────────────────────────────────────


@router.post("/ocr-menu")
async def ocr_menu(req: dict):
    data = await async_call("POST", "/cv/ocr/menu", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-comm")
async def ocr_comm(req: dict):
    data = await async_call("POST", "/cv/ocr/comm", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-driving")
async def ocr_driving(req: dict):
    data = await async_call("POST", "/cv/ocr/driving", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-bankcard")
async def ocr_bankcard(req: dict):
    data = await async_call("POST", "/cv/ocr/bankcard", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-bizlicense")
async def ocr_bizlicense(req: dict):
    data = await async_call("POST", "/cv/ocr/bizlicense", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-drivinglicense")
async def ocr_drivinglicense(req: dict):
    data = await async_call("POST", "/cv/ocr/drivinglicense", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/ocr-idcard")
async def ocr_idcard(req: dict):
    data = await async_call("POST", "/cv/ocr/idcard", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 图像处理 ────────────────────────────────────────────────────────────────────


@router.post("/img-crop")
async def img_crop(req: dict):
    data = await async_call("POST", "/cv/img/aicrop", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/img-qrcode")
async def img_qrcode(req: dict):
    data = await async_call("POST", "/cv/img/qrcode", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
