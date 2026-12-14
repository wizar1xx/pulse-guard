# PulseGuard
Асинхронный микросервис для мониторинга доступности (Uptime) и времени отклика (Latency) веб-сервисов с интерактивным веб-дашбордом.

## Стек
- **Backend:** Python 3.10+, FastAPI, Uvicorn, `aiohttp`, `aiosqlite`
- **Frontend:** Vanilla JS + HTML5 Canvas

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Дашборд откроется на `http://127.0.0.1:8000`

## Скриншот интерфейса
![PulseGuard Dashboard](preview.png)
