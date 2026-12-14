import asyncio, time, httpx
from app.config import CHECK_INTERVAL_SEC, REQUEST_TIMEOUT_SEC, TARGETS
from app.database import save_check

_last_state: dict[str, bool] = {}

async def _probe_target(client: httpx.AsyncClient, target: dict) -> None:
    name, url = target["name"], target["url"]
    start = time.perf_counter()
    try:
        resp = await client.get(url, timeout=REQUEST_TIMEOUT_SEC)
        latency = (time.perf_counter() - start) * 1000
        is_up = 200 <= resp.status_code < 400
        err = None if is_up else f"HTTP {resp.status_code}"
        await save_check(name, url, resp.status_code, latency, is_up, err)
        _log_change(name, url, is_up, err)
    except Exception as exc:
        latency = (time.perf_counter() - start) * 1000
        err = exc.__class__.__name__
        await save_check(name, url, None, latency, False, err)
        _log_change(name, url, False, err)

def _log_change(name: str, url: str, is_up: bool, reason: str | None) -> None:
    if _last_state.get(name) != is_up:
        _last_state[name] = is_up
        print(f"[MONITOR] {name} -> {'UP' if is_up else f'DOWN ({reason})'}")

async def monitoring_loop() -> None:
    async with httpx.AsyncClient(verify=False, follow_redirects=True) as client:
        while True:
            await asyncio.gather(*[_probe_target(client, t) for t in TARGETS])
            await asyncio.sleep(CHECK_INTERVAL_SEC)
