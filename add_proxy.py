import re

with open(r"C:\Users\card\WorkBuddy\2026-06-25-11-48-12\wechat-platform\main.py", "r", encoding="utf-8") as f:
    content = f.read()

proxy_code = '''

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
'''

marker = '# ─── 管理后台 ──────────────────────────────────────────────────────────────────'
if marker in content:
    content = content.replace(marker, proxy_code + '\n' + marker)
    print("Marker found and replaced.")
else:
    print("Marker NOT found! Trying alternate...")
    print(repr(content[-200:]))

with open(r"C:\Users\card\WorkBuddy\2026-06-25-11-48-12\wechat-platform\main.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Done! Proxy endpoint added.")
