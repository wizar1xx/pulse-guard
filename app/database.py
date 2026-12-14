import aiosqlite
from app.config import DB_PATH

async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name TEXT NOT NULL,
                url TEXT NOT NULL,
                status_code INTEGER,
                latency_ms REAL,
                is_up BOOLEAN NOT NULL,
                error_msg TEXT,
                checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("CREATE INDEX IF NOT EXISTS idx_service_time ON checks(service_name, checked_at DESC)")
        await db.commit()

async def save_check(service_name: str, url: str, status_code: int | None, latency_ms: float, is_up: bool, error_msg: str | None = None) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO checks (service_name, url, status_code, latency_ms, is_up, error_msg) VALUES (?, ?, ?, ?, ?, ?)",
            (service_name, url, status_code, round(latency_ms, 2), is_up, error_msg),
        )
        await db.commit()

async def get_latest_statuses() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT c1.* FROM checks c1
            INNER JOIN (SELECT service_name, MAX(id) as max_id FROM checks GROUP BY service_name) c2
            ON c1.id = c2.max_id ORDER BY c1.service_name ASC
        """)
        return [dict(row) for row in await cursor.fetchall()]

async def get_service_history(service_name: str, limit: int = 20) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT status_code, latency_ms, is_up, checked_at FROM checks WHERE service_name = ? ORDER BY id DESC LIMIT ?",
            (service_name, limit),
        )
        return [dict(row) for row in reversed(await cursor.fetchall())]
