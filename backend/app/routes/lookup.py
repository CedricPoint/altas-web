from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.models import LookupRequest, LookupResponse
from app.services.asn import ASNService
from app.services.cache import LocalTTLCache
from app.services.dns import resolve_domain
from app.services.geoip import GeoIPService
from app.services.security import is_public_ip, is_valid_domain, is_valid_ip, sanitize_query

router = APIRouter(prefix="/lookup", tags=["lookup"])

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

cache = LocalTTLCache(DATA_DIR / "lookup_cache.json", ttl_seconds=1800)
geoip_service = GeoIPService()


@router.post("", response_model=LookupResponse)
def lookup_target(payload: LookupRequest):
    query = sanitize_query(payload.query)
    cache_key = f"lookup:{query}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    domain = None
    if is_valid_ip(query):
        ip = query
    elif is_valid_domain(query):
        domain = query
        ip = resolve_domain(query)
    else:
        raise HTTPException(status_code=422, detail="Format de query invalide")

    if not is_public_ip(ip):
        raise HTTPException(status_code=422, detail="Adresse IP privee/non routable")

    geo = geoip_service.lookup(ip)
    asn_data = ASNService.lookup(ip)

    response = LookupResponse(
        query=query,
        ip=ip,
        domain=domain,
        country=geo.get("country"),
        city=geo.get("city"),
        latitude=geo.get("latitude"),
        longitude=geo.get("longitude"),
        provider=geo.get("provider") or asn_data.get("provider"),
        asn=asn_data.get("asn"),
    ).model_dump()

    cache.set(cache_key, response)
    return response
