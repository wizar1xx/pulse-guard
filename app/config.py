from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "pulse.db"

CHECK_INTERVAL_SEC = 5
REQUEST_TIMEOUT_SEC = 5

TARGETS = [
    {"name": "GitHub API", "url": "https://api." + "github.com"},
    {"name": "Google DNS", "url": "https://8.8." + "8.8"},
    {"name": "HTTPBin Healthy", "url": "https://httpbin.org" + "/status/200"},
    {"name": "Simulated Broken API", "url": "https://httpbin.org" + "/status/503"},
]
