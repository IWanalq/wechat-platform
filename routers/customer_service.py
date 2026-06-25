from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional
from core.wechat_client import async_call

router = APIRouter(prefix="/api/cs", tags=["客服消息"])


# ==================== 客服管理 ====================

class KfAddRequest(BaseModel):
    kf_account: str
    nickname: str
    password: str

class KfUpdateRequest(BaseModel):
    kf_account: str
    nickname: str
    password: str

class KfDelRequest(BaseModel):
    kf_account: str

class KfInviteRequest(BaseModel):
    kf_account: str
    invite_wx: str

@router.post("/kf-add")
async def cs_kf_add(body: KfAddRequest):
    data = await async_call("POST", "/customservice/kfaccount/add", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/kf-update")
async def cs_kf_update(body: KfUpdateRequest):
    data = await async_call("POST", "/customservice/kfaccount/update", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/kf-del")
async def cs_kf_del(body: KfDelRequest):
    data = await async_call("POST", "/customservice/kfaccount/del", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/kf-list")
async def cs_kf_list():
    data = await async_call("GET", "/cgi-bin/customservice/getkflist")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/kf-online")
async def cs_kf_online():
    data = await async_call("GET", "/cgi-bin/customservice/getonlinekflist")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/kf-invite")
async def cs_kf_invite(body: KfInviteRequest):
    data = await async_call("POST", "/customservice/kfaccount/inviteworker", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/kf-headimg")
async def cs_kf_headimg(kf_account: str = Query(...)):
    data = await async_call("POST", "/customservice/kfaccount/uploadheadimg", params={"kf_account": kf_account})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ==================== 会话控制 ====================

class SessionCreateRequest(BaseModel):
    kf_account: str
    openid: str

class SessionCloseRequest(BaseModel):
    kf_account: str
    openid: str

@router.post("/session-create")
async def cs_session_create(body: SessionCreateRequest):
    data = await async_call("POST", "/customservice/kfsession/create", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/session-close")
async def cs_session_close(body: SessionCloseRequest):
    data = await async_call("POST", "/customservice/kfsession/close", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/session-get")
async def cs_session_get(openid: str = Query(...)):
    data = await async_call("GET", "/customservice/kfsession/getsession", params={"openid": openid})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/session-list")
async def cs_session_list(kf_account: str = Query(...)):
    data = await async_call("GET", "/customservice/kfsession/getsessionlist", params={"kf_account": kf_account})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/session-wait")
async def cs_session_wait():
    data = await async_call("GET", "/customservice/kfsession/getwaitcase")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ==================== 客服消息 ====================

class MsgSendRequest(BaseModel):
    touser: str
    msgtype: str
    text: Optional[dict] = None
    image: Optional[dict] = None
    voice: Optional[dict] = None
    video: Optional[dict] = None
    music: Optional[dict] = None
    news: Optional[dict] = None
    mpnews: Optional[dict] = None
    menumessage: Optional[dict] = None
    wxcard: Optional[dict] = None
    miniprogrampage: Optional[dict] = None

class MsgTypingRequest(BaseModel):
    touser: str
    command: str

class MsgListRequest(BaseModel):
    starttime: int
    endtime: int
    msgid: int = 1
    number: int = 10000

@router.post("/msg-send")
async def cs_msg_send(body: MsgSendRequest):
    data = await async_call("POST", "/cgi-bin/message/custom/send", json_body=body.dict(exclude_none=True))
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/msg-typing")
async def cs_msg_typing(body: MsgTypingRequest):
    data = await async_call("POST", "/cgi-bin/message/custom/typing", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/msg-list")
async def cs_msg_list(body: MsgListRequest):
    data = await async_call("POST", "/customservice/msgrecord/getmsglist", json_body=body.dict())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
