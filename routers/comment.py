"""
留言管理 API
"""
from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/comment", tags=["留言管理"])


@router.post("/open")
async def comment_open(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/open", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/list")
async def comment_list(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/list", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/close")
async def comment_close(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/close", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/markelect")
async def comment_markelect(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/markelect", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/unmarkelect")
async def comment_unmarkelect(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/unmarkelect", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/delete")
async def comment_delete(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/delete", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/reply-add")
async def comment_reply_add(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/reply/add", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/reply-delete")
async def comment_reply_delete(req: dict):
    data = await async_call("POST", "/cgi-bin/comment/reply/delete", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
