"""
配置管理模块 - config.json 读写 + 热加载
"""

import json
from pathlib import Path

CONFIG_FILE = Path(__file__).parent.parent / "config.json"


def load_config() -> dict:
    """读取配置，文件不存在时创建默认模板"""
    if not CONFIG_FILE.exists():
        default = {
            "appid": "YOUR_APPID",
            "appsecret": "YOUR_APPSECRET",
            "token": "YOUR_WECHAT_TOKEN",
        }
        CONFIG_FILE.write_text(json.dumps(default, indent=2, ensure_ascii=False))
        print("[警告] config.json 不存在，已创建默认配置，请填写后重启")
    return json.loads(CONFIG_FILE.read_text())


def save_config(cfg: dict) -> None:
    """写入配置"""
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False))


# 模块级实例（启动时加载一次，热加载时重新调用 load_config）
CFG = load_config()
