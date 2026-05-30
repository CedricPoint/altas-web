import json
import time
from pathlib import Path


class LocalTTLCache:
    def __init__(self, cache_file: Path, ttl_seconds: int = 3600):
        self.cache_file = cache_file
        self.ttl_seconds = ttl_seconds
        self.items: dict[str, dict] = {}
        self._load()

    def _load(self) -> None:
        if not self.cache_file.exists():
            return
        try:
            self.items = json.loads(self.cache_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            self.items = {}

    def _save(self) -> None:
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        self.cache_file.write_text(json.dumps(self.items, indent=2), encoding="utf-8")

    def get(self, key: str):
        payload = self.items.get(key)
        if not payload:
            return None

        now = time.time()
        if now - payload.get("created_at", 0) > self.ttl_seconds:
            self.items.pop(key, None)
            self._save()
            return None
        return payload.get("value")

    def set(self, key: str, value) -> None:
        self.items[key] = {
            "created_at": time.time(),
            "value": value,
        }
        self._save()
