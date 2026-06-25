from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from core.wechat_client import async_call

router = APIRouter(prefix="/api/draft", tags=["草稿管理"])


class DraftAddRequest(BaseModel):
    articles: List[dict]

class DraftGetRequest(BaseModel):
    media_id: str

class DraftDeleteRequest(BaseModel):
    media_id: str

class DraftUpdateRequest(BaseModel):
    media_id: str
    index: int
    articles: List[dict]

class DraftCountRequest(BaseModel):
    pass

class DraftBatchGetRequest(BaseModel):
    offset: int = 0
    count: int = 20
    no_content: int = 0

class DraftSwitchRequest(BaseModel):
    media_id: str
    index: int

class ProductCardRequest(BaseModel):
    product_id: str
    scene: Optional[int] = None


@router.post("/add")
async def draft_add(body: DraftAddRequest):
    data = await async_call("POST", "/cgi-bin/draft/add", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/get")
async def draft_get(body: DraftGetRequest):
    data = await async_call("POST", "/cgi-bin/draft/get", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/delete")
async def draft_delete(body: DraftDeleteRequest):
    data = await async_call("POST", "/cgi-bin/draft/delete", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/update")
async def draft_update(body: DraftUpdateRequest):
    data = await async_call("POST", "/cgi-bin/draft/update", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/count")
async def draft_count(body: DraftCountRequest):
    data = await async_call("POST", "/cgi-bin/draft/count", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/batchget")
async def draft_batchget(body: DraftBatchGetRequest):
    data = await async_call("POST", "/cgi-bin/draft/batchget", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/switch")
async def draft_switch(body: DraftSwitchRequest):
    data = await async_call("POST", "/cgi-bin/draft/switch", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/product-card")
async def draft_product_card(body: ProductCardRequest):
    data = await async_call("POST", "/channels/ec/service/product/getcardinfo", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
