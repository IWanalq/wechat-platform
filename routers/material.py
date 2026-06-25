from fastapi import APIRouter, Query, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from core.wechat_client import async_call

router = APIRouter(prefix="/api/material", tags=["素材管理"])


# ==================== 永久素材 ====================

class MaterialGetRequest(BaseModel):
    media_id: str

@router.post("/get")
async def material_get(body: MaterialGetRequest):
    data = await async_call("POST", "/cgi-bin/material/get_material", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/count")
async def material_count():
    data = await async_call("GET", "/cgi-bin/material/get_materialcount")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MaterialBatchGetRequest(BaseModel):
    type: str
    offset: int = 0
    count: int = 20

@router.post("/batchget")
async def material_batchget(body: MaterialBatchGetRequest):
    data = await async_call("POST", "/cgi-bin/material/batchget_material", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MaterialAddRequest(BaseModel):
    media_id: str
    type: Optional[str] = None

@router.post("/add")
async def material_add(body: MaterialAddRequest):
    data = await async_call("POST", "/cgi-bin/material/add_material", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


class MaterialDelRequest(BaseModel):
    media_id: str

@router.post("/del")
async def material_del(body: MaterialDelRequest):
    data = await async_call("POST", "/cgi-bin/material/del_material", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/uploadimg")
async def material_uploadimg(file: UploadFile = File(...)):
    # Note: This endpoint handles multipart/form-data for article images
    data = await async_call("POST", "/cgi-bin/media/uploadimg")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ==================== 临时素材 ====================

@router.get("/get-temp")
async def material_get_temp(media_id: str = Query(...)):
    data = await async_call("GET", "/cgi-bin/media/get", params={"media_id": media_id})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upload-temp")
async def material_upload_temp(file: UploadFile = File(...), type: str = Query(...)):
    # Note: This endpoint handles multipart/form-data for temporary media upload
    data = await async_call("POST", "/cgi-bin/media/upload", params={"type": type})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/get-voice")
async def material_get_voice(media_id: str = Query(...)):
    data = await async_call("GET", "/cgi-bin/media/get/jssdk", params={"media_id": media_id})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
