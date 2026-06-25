"""
共享 Pydantic 模型
"""

from typing import Optional, Any
from pydantic import BaseModel


class WechatResponse(BaseModel):
    """统一响应格式"""
    wechat_errcode: int = 0
    wechat_errmsg: str = "ok"
    data: Any = None
    _platform: dict = {"cached": False}


class TemplateMsgRequest(BaseModel):
    """模板消息发送请求"""
    openid: str
    template_id: str
    data: dict
    url: Optional[str] = ""
    miniprogram: Optional[dict] = None
    client_msg_id: Optional[str] = ""


class BatchSendRequest(BaseModel):
    """群发模板消息请求"""
    template_id: str
    data: dict
    url: Optional[str] = ""
