"""
用户管理路由 - 标签管理 / 用户信息 / 粉丝管理 / OpenID 转换
"""

from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel
from typing import Optional
from core.wechat_client import async_call
from core.database import get_db

router = APIRouter(prefix="/api/user", tags=["用户管理"])


# ═══════════════════════════════════════════════════════════════
#  Pydantic 请求模型
# ═══════════════════════════════════════════════════════════════

class TagRequest(BaseModel):
    """标签创建/更新/删除通用请求"""
    tag: dict


class TagMembersRequest(BaseModel):
    """批量打标签/取消标签请求"""
    openid_list: list
    tagid: int


class GetIdListRequest(BaseModel):
    """获取用户身上的标签"""
    openid: str


class BlacklistMembersRequest(BaseModel):
    """拉黑/取消拉黑用户请求"""
    openid_list: list


class GetBlacklistRequest(BaseModel):
    """获取黑名单列表请求"""
    begin_openid: str = ""


class BatchGetInfoRequest(BaseModel):
    """批量获取用户信息请求"""
    user_list: list


class UpdateRemarkRequest(BaseModel):
    """设置用户备注名请求"""
    openid: str
    remark: str


class ChangeOpenIdRequest(BaseModel):
    """OpenID 转换请求"""
    from_appid: str
    openid_list: list


# ═══════════════════════════════════════════════════════════════
#  标签管理 (8)
# ═══════════════════════════════════════════════════════════════

@router.get("/tag-get")
async def tag_get():
    """获取公众号已创建的标签"""
    data = await async_call("GET", "/cgi-bin/user/tag/get")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/tags-list")
async def tags_list():
    """获取公众号所有标签"""
    data = await async_call("GET", "/cgi-bin/tags/get")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-create")
async def tags_create(req: TagRequest):
    """创建标签"""
    data = await async_call("POST", "/cgi-bin/tags/create", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-update")
async def tags_update(req: TagRequest):
    """编辑标签"""
    data = await async_call("POST", "/cgi-bin/tags/update", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-delete")
async def tags_delete(req: TagRequest):
    """删除标签"""
    data = await async_call("POST", "/cgi-bin/tags/delete", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-batch-untag")
async def tags_batch_untag(req: TagMembersRequest):
    """批量为用户取消标签"""
    data = await async_call("POST", "/cgi-bin/tags/members/batchuntagging", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-batch-tag")
async def tags_batch_tag(req: TagMembersRequest):
    """批量为用户打标签"""
    data = await async_call("POST", "/cgi-bin/tags/members/batchtagging", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/tags-get-user-tags")
async def tags_get_user_tags(req: GetIdListRequest):
    """获取用户身上的标签列表"""
    data = await async_call("POST", "/cgi-bin/tags/getidlist", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════
#  用户信息 (7)
# ═══════════════════════════════════════════════════════════════

@router.post("/unblacklist")
async def unblacklist(req: BlacklistMembersRequest):
    """取消拉黑用户"""
    data = await async_call("POST", "/cgi-bin/tags/members/batchunblacklist", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/getblacklist")
async def getblacklist(req: GetBlacklistRequest):
    """获取公众号黑名单列表"""
    data = await async_call("POST", "/cgi-bin/tags/members/getblacklist", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/info")
async def user_info(openid: str = Query(..., description="用户 OpenID")):
    """获取用户基本信息（需关注）"""
    data = await async_call("GET", "/cgi-bin/user/info", params={"openid": openid})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/batchget-info")
async def batchget_info(req: BatchGetInfoRequest):
    """批量获取用户基本信息"""
    data = await async_call("POST", "/cgi-bin/user/info/batchget", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/list")
async def user_list(next_openid: str = Query(default="", description="第一个拉取的 OpenID，不填默认从头开始")):
    """获取关注用户列表"""
    data = await async_call("GET", "/cgi-bin/user/get", params={"next_openid": next_openid})
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/blacklist")
async def blacklist(req: BlacklistMembersRequest):
    """拉黑用户"""
    data = await async_call("POST", "/cgi-bin/tags/members/batchblacklist", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/updateremark")
async def updateremark(req: UpdateRemarkRequest):
    """设置用户备注名"""
    data = await async_call("POST", "/cgi-bin/user/info/updateremark", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════
#  转换 OpenID (1)
# ═══════════════════════════════════════════════════════════════

@router.post("/change-openid")
async def change_openid(req: ChangeOpenIdRequest):
    """将公众号/小程序 OpenID 转换为同一开放平台下的 UnionID 或其他应用的 OpenID"""
    data = await async_call("POST", "/cgi-bin/changeopenid", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


# ═══════════════════════════════════════════════════════════════
#  粉丝管理 - 本地数据库 (3)
# ═══════════════════════════════════════════════════════════════

@router.get("/fans")
async def list_fans(subscribed: Optional[int] = Query(default=None, description="筛选订阅状态：1=已关注, 0=已取关")):
    """获取本地数据库粉丝列表"""
    conn = get_db()
    if subscribed is not None:
        rows = conn.execute(
            "SELECT * FROM fans WHERE subscribed=? ORDER BY created_at DESC", (subscribed,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM fans ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/fans-count")
async def fans_count():
    """获取本地数据库粉丝统计"""
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM fans WHERE subscribed=1").fetchone()[0]
    unsub = conn.execute("SELECT COUNT(*) FROM fans WHERE subscribed=0").fetchone()[0]
    conn.close()
    return {"subscribed": total, "unsubscribed": unsub, "total": total + unsub}


@router.get("/fan-detail/{openid}")
async def fan_detail(openid: str):
    """
    获取粉丝详情（基本信息 + 消息记录）
    返回粉丝信息和该粉丝的所有模板消息发送记录
    """
    conn = get_db()
    fan = conn.execute("SELECT * FROM fans WHERE openid=?", (openid,)).fetchone()
    if not fan:
        conn.close()
        raise HTTPException(404, f"未找到粉丝 {openid}")

    msgs = conn.execute(
        "SELECT * FROM message_log WHERE openid=? ORDER BY created_at DESC LIMIT 100",
        (openid,),
    ).fetchall()
    conn.close()
    return {
        "fan": dict(fan),
        "messages": [dict(m) for m in msgs],
    }


@router.post("/fans-sync")
async def fans_sync():
    """
    从微信 API 同步粉丝列表到本地数据库。
    流程：
      1. 调用 /cgi-bin/user/get 拉取所有关注者 openid
      2. 分批（每批 100 个）调用 /cgi-bin/user/info/batchget 获取昵称等信息
      3. 写入/更新本地 fans 表
    返回: { synced: 新增/更新数, total_wechat: 微信端关注总数 }
    """
    # 1. 拉取所有 openid（处理分页）
    all_openids = []
    next_openid = ""
    while True:
        data = await async_call("GET", "/cgi-bin/user/get",
                                params={"next_openid": next_openid} if next_openid else {})
        if data.get("errcode", 0) != 0:
            return {"errcode": data.get("errcode"), "errmsg": data.get("errmsg", "获取用户列表失败")}

        openid_list = data.get("data", {}).get("openid", [])
        all_openids.extend(openid_list)
        next_openid = data.get("next_openid", "")
        if not next_openid or next_openid == "":
            break

    if not all_openids:
        return {"synced": 0, "total_wechat": 0, "msg": "微信端暂无关注用户"}

    # 2. 分批获取用户信息（每批最多 100 个）
    synced_count = 0
    batch_size = 100
    now_ts = int(__import__("time").time())

    for i in range(0, len(all_openids), batch_size):
        batch = all_openids[i:i + batch_size]
        user_list = [{"openid": oid, "lang": "zh_CN"} for oid in batch]
        info_data = await async_call("POST", "/cgi-bin/user/info/batchget",
                                     json_body={"user_list": user_list})

        user_info_list = info_data.get("user_info_list", [])
        if not user_info_list:
            continue

        # 3. 写入本地数据库
        conn = get_db()
        try:
            for u in user_info_list:
                oid = u.get("openid", "")
                nick = u.get("nickname", "")
                sub = 1 if u.get("subscribe", 0) == 1 else 0
                sub_ts = u.get("subscribe_time", now_ts)
                conn.execute("""
                    INSERT INTO fans (openid, nickname, subscribed, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(openid) DO UPDATE SET
                        nickname=excluded.nickname,
                        subscribed=excluded.subscribed,
                        created_at=MIN(fans.created_at, excluded.created_at),
                        updated_at=excluded.updated_at
                """, (oid, nick, sub, sub_ts, now_ts))
                synced_count += 1
            conn.commit()
        finally:
            conn.close()

    return {"synced": synced_count, "total_wechat": len(all_openids),
            "msg": f"同步完成：{synced_count} 条数据已更新"}
