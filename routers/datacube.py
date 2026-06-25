"""
数据统计 API
"""
from fastapi import APIRouter
from core.wechat_client import async_call

router = APIRouter(prefix="/api/datacube", tags=["数据统计"])

# ─── 用户数据 ────────────────────────────────────────────────────────────────────


@router.post("/user-summary")
async def user_summary(req: dict):
    data = await async_call("POST", "/datacube/getusersummary", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/user-cumulate")
async def user_cumulate(req: dict):
    data = await async_call("POST", "/datacube/getusercumulate", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 图文数据 ────────────────────────────────────────────────────────────────────


@router.post("/article-summary")
async def article_summary(req: dict):
    data = await async_call("POST", "/datacube/getarticlesummary", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/article-total")
async def article_total(req: dict):
    data = await async_call("POST", "/datacube/getarticletotal", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/user-read")
async def user_read(req: dict):
    data = await async_call("POST", "/datacube/getuserread", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/user-read-hour")
async def user_read_hour(req: dict):
    data = await async_call("POST", "/datacube/getuserreadhour", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/user-share")
async def user_share(req: dict):
    data = await async_call("POST", "/datacube/getusershare", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/user-share-hour")
async def user_share_hour(req: dict):
    data = await async_call("POST", "/datacube/getusersharehour", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/article-read")
async def article_read(req: dict):
    data = await async_call("POST", "/datacube/getarticleread", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/article-share")
async def article_share(req: dict):
    data = await async_call("POST", "/datacube/getarticleshare", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/biz-summary")
async def biz_summary(req: dict):
    data = await async_call("POST", "/datacube/getbizsummary", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/article-total-detail")
async def article_total_detail(req: dict):
    data = await async_call("POST", "/datacube/getarticletotaldetail", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 消息数据 ────────────────────────────────────────────────────────────────────


@router.post("/upstream-msg")
async def upstream_msg(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsg", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-hour")
async def upstream_msg_hour(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsghour", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-week")
async def upstream_msg_week(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsgweek", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-month")
async def upstream_msg_month(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsgmonth", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-dist")
async def upstream_msg_dist(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsgdist", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-dist-week")
async def upstream_msg_dist_week(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsgdistweek", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/upstream-msg-dist-month")
async def upstream_msg_dist_month(req: dict):
    data = await async_call("POST", "/datacube/getupstreammsgdistmonth", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ─── 接口数据 ────────────────────────────────────────────────────────────────────


@router.post("/interface-summary")
async def interface_summary(req: dict):
    data = await async_call("POST", "/datacube/getinterfacesummary", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/interface-summary-hour")
async def interface_summary_hour(req: dict):
    data = await async_call("POST", "/datacube/getinterfacesummaryhour", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
