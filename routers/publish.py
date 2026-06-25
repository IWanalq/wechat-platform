from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from core.wechat_client import async_call

router = APIRouter(prefix="/api/publish", tags=["发布能力"])


class PublishSubmitRequest(BaseModel):
    media_id: str

class PublishGetRequest(BaseModel):
    publish_id: str

class PublishGetArticleRequest(BaseModel):
    publish_id: str
    article_idx: Optional[int] = 0

class PublishBatchGetRequest(BaseModel):
    publish_id: str
    article_idx: Optional[int] = 0

class PublishDeleteRequest(BaseModel):
    article_id: str
    index: int


@router.post("/submit")
async def publish_submit(body: PublishSubmitRequest):
    data = await async_call("POST", "/cgi-bin/freepublish/submit", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/get")
async def publish_get(body: PublishGetRequest):
    data = await async_call("POST", "/cgi-bin/freepublish/get", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/getarticle")
async def publish_get_article(body: PublishGetArticleRequest):
    data = await async_call("POST", "/cgi-bin/freepublish/getarticle", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/batchget")
async def publish_batchget(body: PublishBatchGetRequest):
    data = await async_call("POST", "/cgi-bin/freepublish/batchget", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/delete")
async def publish_delete(body: PublishDeleteRequest):
    data = await async_call("POST", "/cgi-bin/freepublish/delete", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
