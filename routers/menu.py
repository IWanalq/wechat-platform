"""
自定义菜单路由 - 菜单创建/查询/删除/个性化菜单
"""

from fastapi import APIRouter
from pydantic import BaseModel
from core.wechat_client import async_call

router = APIRouter(prefix="/api/menu", tags=["自定义菜单"])


# ═══════════════════════════════════════════════════════════════
#  Pydantic 请求模型
# ═══════════════════════════════════════════════════════════════

class MenuCreateRequest(BaseModel):
    """创建/设置菜单请求"""
    button: list


class AddConditionalRequest(BaseModel):
    """添加个性化菜单请求"""
    button: list
    matchrule: dict


class DelConditionalRequest(BaseModel):
    """删除个性化菜单请求"""
    menuid: int


class TryMatchRequest(BaseModel):
    """测试个性化菜单匹配请求"""
    user_id: str


# ═══════════════════════════════════════════════════════════════
#  菜单接口 (7)
# ═══════════════════════════════════════════════════════════════

@router.post("/create")
async def menu_create(req: MenuCreateRequest):
    """创建/设置自定义菜单"""
    data = await async_call("POST", "/cgi-bin/menu/create", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/selfmenu-info")
async def selfmenu_info():
    """获取自定义菜单配置（含个性化菜单）"""
    data = await async_call("GET", "/cgi-bin/get_current_selfmenu_info")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/get")
async def menu_get():
    """查询自定义菜单（仅返回默认菜单）"""
    data = await async_call("GET", "/cgi-bin/menu/get")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/delete")
async def menu_delete():
    """删除自定义菜单（使用 POST 调用微信接口）"""
    data = await async_call("POST", "/cgi-bin/menu/delete")
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/add-conditional")
async def menu_add_conditional(req: AddConditionalRequest):
    """创建个性化菜单"""
    data = await async_call("POST", "/cgi-bin/menu/addconditional", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/del-conditional")
async def menu_del_conditional(req: DelConditionalRequest):
    """删除个性化菜单"""
    data = await async_call("POST", "/cgi-bin/menu/delconditional", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/trymatch")
async def menu_trymatch(req: TryMatchRequest):
    """测试个性化菜单匹配结果"""
    data = await async_call("POST", "/cgi-bin/menu/trymatch", json_body=req.model_dump())
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
