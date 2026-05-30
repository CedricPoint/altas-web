import os
from pathlib import Path

import geoip2.database
import requests


class GeoIPService:
    def __init__(self) -> None:
        default_mmdb = Path(__file__).resolve().parents[2] / "data" / "GeoLite2-City.mmdb"
        self.mmdb_path = Path(os.getenv("GEOLITE2_DB", str(default_mmdb)))
        self.reader = None
        if self.mmdb_path.exists():
            try:
                self.reader = geoip2.database.Reader(str(self.mmdb_path))
            except Exception:
                self.reader = None

    def lookup(self, ip: str) -> dict:
        mmdb_data = self._lookup_mmdb(ip)
        if mmdb_data:
            return mmdb_data

        ip_api_data = self._lookup_ip_api(ip)
        if ip_api_data:
            return ip_api_data

        ipinfo_data = self._lookup_ipinfo(ip)
        if ipinfo_data:
            return ipinfo_data

        return {
            "country": None,
            "city": None,
            "latitude": None,
            "longitude": None,
            "provider": None,
        }

    def _lookup_mmdb(self, ip: str) -> dict | None:
        if not self.reader:
            return None
        try:
            city = self.reader.city(ip)
            return {
                "country": city.country.name,
                "city": city.city.name,
                "latitude": city.location.latitude,
                "longitude": city.location.longitude,
                "provider": None,
            }
        except Exception:
            return None

    @staticmethod
    def _lookup_ip_api(ip: str) -> dict | None:
        try:
            response = requests.get(
                f"http://ip-api.com/json/{ip}",
                params={"fields": "status,country,city,lat,lon,isp"},
                timeout=4,
            )
            data = response.json()
            if data.get("status") != "success":
                return None
            return {
                "country": data.get("country"),
                "city": data.get("city"),
                "latitude": data.get("lat"),
                "longitude": data.get("lon"),
                "provider": data.get("isp"),
            }
        except Exception:
            return None

    @staticmethod
    def _lookup_ipinfo(ip: str) -> dict | None:
        try:
            response = requests.get(f"https://ipinfo.io/{ip}/json", timeout=4)
            data = response.json()
            loc = (data.get("loc") or ",").split(",")
            lat = float(loc[0]) if loc[0] else None
            lng = float(loc[1]) if len(loc) > 1 and loc[1] else None
            return {
                "country": data.get("country"),
                "city": data.get("city"),
                "latitude": lat,
                "longitude": lng,
                "provider": data.get("org"),
            }
        except Exception:
            return None
