import ipaddress
import re
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

DOMAIN_REGEX = re.compile(r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*$")


def sanitize_query(raw_query: str) -> str:
    query = (raw_query or "").strip().lower()
    if not query:
        raise HTTPException(status_code=422, detail="Query vide")
    if len(query) > 253:
        raise HTTPException(status_code=422, detail="Query trop longue")
    return query


def is_valid_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def is_public_ip(value: str) -> bool:
    ip = ipaddress.ip_address(value)
    return not (ip.is_private or ip.is_loopback or ip.is_multicast or ip.is_reserved)


def is_valid_domain(value: str) -> bool:
    if is_valid_ip(value):
        return False
    if value.endswith("."):
        value = value[:-1]
    return bool(DOMAIN_REGEX.match(value))


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.ip_events: defaultdict[str, deque] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/api/lookup"):
            client_ip = request.client.host if request.client else "unknown"
            events = self.ip_events[client_ip]
            now = time.time()

            while events and now - events[0] > self.window_seconds:
                events.popleft()

            if len(events) >= self.max_requests:
                return JSONResponse(status_code=429, content={"detail": "Trop de requetes"})

            events.append(now)

        return await call_next(request)
