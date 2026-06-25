from fastapi import APIRouter
from pydantic import BaseModel
from core.wechat_client import async_call

router = APIRouter(prefix="/api/store", tags=["微信门店"])


# ==================== 微信门店 ====================

@router.post("/merchant-category")
async def store_merchant_category(req: dict):
    data = await async_call("POST", "/wxa/get_merchant_category", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/apply-merchant")
async def store_apply_merchant(req: dict):
    data = await async_call("POST", "/wxa/apply_merchant", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/merchant-audit")
async def store_merchant_audit(req: dict):
    data = await async_call("POST", "/wxa/get_merchant_audit_info", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/modify-merchant")
async def store_modify_merchant(req: dict):
    data = await async_call("POST", "/wxa/modify_merchant", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.get("/district")
async def store_district(req: dict = {}):
    data = await async_call("GET", "/wxa/get_district", params=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/search-map")
async def store_search_map(req: dict):
    data = await async_call("POST", "/wxa/search_map_poi", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/add")
async def store_add(req: dict):
    data = await async_call("POST", "/wxa/add_store", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/info")
async def store_info(req: dict):
    data = await async_call("POST", "/wxa/get_store_info", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/list")
async def store_list(req: dict):
    data = await async_call("POST", "/wxa/get_store_list", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/delete")
async def store_delete(req: dict):
    data = await async_call("POST", "/wxa/del_store", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/update")
async def store_update(req: dict):
    data = await async_call("POST", "/wxa/update_store", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}


@router.post("/create-map")
async def store_create_map(req: dict):
    data = await async_call("POST", "/wxa/create_map_poi", json_body=req)
    return {"errcode": data.get("errcode", 0), "errmsg": data.get("errmsg", "ok"), "data": data}
