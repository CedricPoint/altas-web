import requests


class ASNService:
    @staticmethod
    def lookup(ip: str) -> dict:
        ipinfo = ASNService._ipinfo(ip)
        if ipinfo:
            return ipinfo

        ip_api = ASNService._ip_api(ip)
        if ip_api:
            return ip_api

        return {"asn": None, "provider": None}

    @staticmethod
    def _ipinfo(ip: str) -> dict | None:
        try:
            response = requests.get(f"https://ipinfo.io/{ip}/json", timeout=4)
            data = response.json()
            return {
                "asn": data.get("org"),
                "provider": data.get("org"),
            }
        except Exception:
            return None

    @staticmethod
    def _ip_api(ip: str) -> dict | None:
        try:
            response = requests.get(
                f"http://ip-api.com/json/{ip}",
                params={"fields": "status,as,isp"},
                timeout=4,
            )
            data = response.json()
            if data.get("status") != "success":
                return None
            return {
                "asn": data.get("as"),
                "provider": data.get("isp"),
            }
        except Exception:
            return None
