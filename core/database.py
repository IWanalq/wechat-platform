"""
数据库模块 - SQLite 连接管理 + 表初始化 + WAL 模式
"""

import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).parent.parent / "data.db"


def get_db() -> sqlite3.Connection:
    """获取数据库连接（WAL 模式，支持并发读）"""
    conn = sqlite3.connect(str(DB_FILE))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    """初始化表结构"""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS fans (
            openid      TEXT PRIMARY KEY,
            nickname    TEXT DEFAULT '',
            subscribed  INTEGER DEFAULT 1,
            created_at  INTEGER DEFAULT (strftime('%s','now')),
            updated_at  INTEGER DEFAULT (strftime('%s','now'))
        );
        CREATE TABLE IF NOT EXISTS message_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            openid      TEXT,
            template_id TEXT,
            content     TEXT,
            status      TEXT,
            is_read     INTEGER DEFAULT 0,
            created_at  INTEGER DEFAULT (strftime('%s','now'))
        );
    """)
    conn.commit()
    # 兼容旧表：如果 is_read 列不存在则添加
    try:
        conn.execute("ALTER TABLE message_log ADD COLUMN is_read INTEGER DEFAULT 0")
        conn.commit()
    except Exception:
        pass  # 列已存在
    conn.close()
