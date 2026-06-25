"""
微信公众号测试平台 - FastAPI 后端
架构：core 模块 + 19 个 routers 模块 + 管理后台
"""

import hashlib
import json
import time
import httpx
import xml.etree.ElementTree as ET
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query, Request, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from core.config import load_config, CONFIG_FILE
from core.database import init_db, get_db, DB_FILE
from core.wechat_client import get_access_token, clear_token_cache, _token_cache

# ─── 微信签名验证 ──────────────────────────────────────────────────────────────
def check_signature(token: str, timestamp: str, nonce: str, signature: str) -> bool:
    items = sorted([token, timestamp, nonce])
    s = "".join(items)
    digest = hashlib.sha1(s.encode()).hexdigest()
    return digest == signature

# ─── 解析微信 XML 消息 ─────────────────────────────────────────────────────────
def parse_xml(body: bytes) -> dict:
    root = ET.fromstring(body)
    return {child.tag: (child.text or "") for child in root}

def build_text_reply(to_user: str, from_user: str, content: str) -> str:
    ts = int(time.time())
    return (
        f"<xml>"
        f"<ToUserName><![CDATA[{to_user}]]></ToUserName>"
        f"<FromUserName><![CDATA[{from_user}]]></FromUserName>"
        f"<CreateTime>{ts}</CreateTime>"
        f"<MsgType><![CDATA[text]]></MsgType>"
        f"<Content><![CDATA[{content}]]></Content>"
        f"</xml>"
    )

# ─── FastAPI App ───────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print(f"[启动] 数据库初始化完成: {DB_FILE}")
    yield

app = FastAPI(title="微信服务号全API平台", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")

# ─── 挂载所有 Router ───────────────────────────────────────────────────────────
from routers.basic import router as basic_router
from routers.openapi_mgmt import router as openapi_mgmt_router
from routers.menu import router as menu_router
from routers.message import router as message_router
from routers.customer_service import router as customer_service_router
from routers.material import router as material_router
from routers.draft import router as draft_router
from routers.comment import router as comment_router
from routers.publish import router as publish_router
from routers.user import router as user_router
from routers.qrcode import router as qrcode_router
from routers.datacube import router as datacube_router
from routers.web_dev import router as web_dev_router
from routers.ai import router as ai_router
from routers.store import router as store_router
from routers.invoice import router as invoice_router
from routers.nontax import router as nontax_router
from routers.marketcode import router as marketcode_router
from routers.medical import router as medical_router

app.include_router(basic_router)
app.include_router(openapi_mgmt_router)
app.include_router(menu_router)
app.include_router(message_router)
app.include_router(customer_service_router)
app.include_router(material_router)
app.include_router(draft_router)
app.include_router(comment_router)
app.include_router(publish_router)
app.include_router(user_router)
app.include_router(qrcode_router)
app.include_router(datacube_router)
app.include_router(web_dev_router)
app.include_router(ai_router)
app.include_router(store_router)
app.include_router(invoice_router)
app.include_router(nontax_router)
app.include_router(marketcode_router)
app.include_router(medical_router)

# ─── 微信回调入口 ──────────────────────────────────────────────────────────────
@app.get("/wx", response_class=PlainTextResponse)
async def wx_verify(
    signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    echostr: str = Query(...),
):
    """微信服务器接入验证"""
    cfg = load_config()
    if check_signature(cfg["token"], timestamp, nonce, signature):
        return echostr
    raise HTTPException(403, "签名验证失败")


@app.post("/wx", response_class=PlainTextResponse)
async def wx_callback(
    request: Request,
    signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
):
    """接收微信推送的事件/消息"""
    cfg = load_config()
    if not check_signature(cfg["token"], timestamp, nonce, signature):
        raise HTTPException(403, "签名验证失败")

    body = await request.body()
    msg = parse_xml(body)
    msg_type = msg.get("MsgType", "")
    event = msg.get("Event", "")
    openid = msg.get("FromUserName", "")
    to_user = msg.get("ToUserName", "")

    conn = get_db()
    try:
        if msg_type == "event":
            if event == "subscribe":
                conn.execute("""
                    INSERT INTO fans (openid, subscribed, updated_at)
                    VALUES (?, 1, strftime('%s','now'))
                    ON CONFLICT(openid) DO UPDATE SET
                        subscribed=1, updated_at=strftime('%s','now')
                """, (openid,))
                conn.commit()
                reply = build_text_reply(openid, to_user, "感谢关注！欢迎使用微信测试平台。")
                return reply

            elif event == "unsubscribe":
                conn.execute("""
                    UPDATE fans SET subscribed=0, updated_at=strftime('%s','now')
                    WHERE openid=?
                """, (openid,))
                conn.commit()

        elif msg_type == "text":
            text = msg.get("Content", "").strip()
            reply = build_text_reply(openid, to_user, f"收到你的消息：{text}")
            return reply

    finally:
        conn.close()

    return "success"


# ─── 平台管理 API ──────────────────────────────────────────────────────────────

@app.get("/api/config", summary="查看当前配置")
async def get_config():
    cfg = load_config()
    return {
        "appid": cfg.get("appid", ""),
        "appsecret": cfg.get("appsecret", ""),
        "token": cfg.get("token", ""),
        "qrcode_url": cfg.get("qrcode_url", ""),
        "v": "20260625b",
    }


@app.post("/api/config", summary="更新配置")
async def update_config(body: dict):
    cfg = load_config()
    cfg.update({k: v for k, v in body.items() if k in ("appid", "appsecret", "token", "qrcode_url")})
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False))
    clear_token_cache()
    return {"ok": True}


@app.get("/api/_test")
async def _test():
    return {"ok": True, "msg": "NEW_CODE_20260625"}

@app.get("/api/token", summary="获取当前 Access Token")
async def api_get_token():
    token, errcode, errmsg = await get_access_token()
    if errcode != 0:
        return {"errcode": errcode, "errmsg": errmsg}
    remaining = max(0, int(_token_cache["expires_at"] - time.time()))
    return {"errcode": 0, "access_token": token[:8] + "...", "expires_in": remaining}




# ─── 图片代理（绕过微信 referer 校验）─────────────────────────────────────
@app.get("/api/proxy/image")
async def proxy_image(url: str):
    """代理图片请求，绕过跨站保护。仅允许 mmbiz.qpic.cn。"""
    if "mmbiz.qpic.cn" not in url:
        return PlainTextResponse("forbidden", status_code=403)
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                url,
                headers={"referer": "https://mp.weixin.qq.com/", "user-agent": "Mozilla/5.0"},
            )
        return Response(content=resp.content, media_type=resp.headers.get("content-type", "image/jpeg"))
    except Exception as e:
        return PlainTextResponse(str(e), status_code=502)

# ─── 管理后台 ──────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def admin_index():
    html = Path(__file__).parent / "static" / "index.html"
    return HTMLResponse(html.read_text(encoding="utf-8"))
