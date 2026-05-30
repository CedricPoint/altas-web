import json
import random
from pathlib import Path


def build_nodes(target_size: int = 5000) -> list[dict]:
    random.seed(42)

    providers = [
        ("Google", "AS15169"),
        ("Cloudflare", "AS13335"),
        ("Amazon AWS", "AS16509"),
        ("Microsoft Azure", "AS8075"),
        ("Meta", "AS32934"),
        ("Netflix", "AS2906"),
        ("OVHcloud", "AS16276"),
        ("DigitalOcean", "AS14061"),
        ("Linode", "AS63949"),
        ("Hetzner", "AS24940"),
        ("Alibaba Cloud", "AS45102"),
        ("Tencent Cloud", "AS132203"),
        ("DE-CIX", "AS6695"),
        ("LINX", "AS5459"),
        ("AMS-IX", "AS1200"),
        ("France-IX", "AS51706"),
    ]

    types = ["DNS", "CDN", "Cloud", "IXP", "Hosting", "Root DNS"]

    cities = [
        ("Ashburn", "United States", 39.0438, -77.4874, "North America"),
        ("New York", "United States", 40.7128, -74.0060, "North America"),
        ("San Francisco", "United States", 37.7749, -122.4194, "North America"),
        ("Los Angeles", "United States", 34.0522, -118.2437, "North America"),
        ("Chicago", "United States", 41.8781, -87.6298, "North America"),
        ("Toronto", "Canada", 43.6532, -79.3832, "North America"),
        ("Montreal", "Canada", 45.5017, -73.5673, "North America"),
        ("Mexico City", "Mexico", 19.4326, -99.1332, "North America"),
        ("London", "United Kingdom", 51.5072, -0.1276, "Europe"),
        ("Paris", "France", 48.8566, 2.3522, "Europe"),
        ("Frankfurt", "Germany", 50.1109, 8.6821, "Europe"),
        ("Amsterdam", "Netherlands", 52.3676, 4.9041, "Europe"),
        ("Madrid", "Spain", 40.4168, -3.7038, "Europe"),
        ("Milan", "Italy", 45.4642, 9.1900, "Europe"),
        ("Warsaw", "Poland", 52.2297, 21.0122, "Europe"),
        ("Stockholm", "Sweden", 59.3293, 18.0686, "Europe"),
        ("Dublin", "Ireland", 53.3498, -6.2603, "Europe"),
        ("Zurich", "Switzerland", 47.3769, 8.5417, "Europe"),
        ("Singapore", "Singapore", 1.3521, 103.8198, "Asia"),
        ("Tokyo", "Japan", 35.6762, 139.6503, "Asia"),
        ("Osaka", "Japan", 34.6937, 135.5023, "Asia"),
        ("Seoul", "South Korea", 37.5665, 126.9780, "Asia"),
        ("Hong Kong", "Hong Kong", 22.3193, 114.1694, "Asia"),
        ("Mumbai", "India", 19.0760, 72.8777, "Asia"),
        ("Bangalore", "India", 12.9716, 77.5946, "Asia"),
        ("Delhi", "India", 28.6139, 77.2090, "Asia"),
        ("Dubai", "UAE", 25.2048, 55.2708, "Asia"),
        ("Tel Aviv", "Israel", 32.0853, 34.7818, "Asia"),
        ("Jakarta", "Indonesia", -6.2088, 106.8456, "Asia"),
        ("Bangkok", "Thailand", 13.7563, 100.5018, "Asia"),
        ("Taipei", "Taiwan", 25.0330, 121.5654, "Asia"),
        ("Beijing", "China", 39.9042, 116.4074, "Asia"),
        ("Shanghai", "China", 31.2304, 121.4737, "Asia"),
        ("Guangzhou", "China", 23.1291, 113.2644, "Asia"),
        ("Sao Paulo", "Brazil", -23.5505, -46.6333, "South America"),
        ("Rio de Janeiro", "Brazil", -22.9068, -43.1729, "South America"),
        ("Buenos Aires", "Argentina", -34.6037, -58.3816, "South America"),
        ("Santiago", "Chile", -33.4489, -70.6693, "South America"),
        ("Bogota", "Colombia", 4.7110, -74.0721, "South America"),
        ("Lima", "Peru", -12.0464, -77.0428, "South America"),
        ("Johannesburg", "South Africa", -26.2041, 28.0473, "Africa"),
        ("Cape Town", "South Africa", -33.9249, 18.4241, "Africa"),
        ("Nairobi", "Kenya", -1.2921, 36.8219, "Africa"),
        ("Lagos", "Nigeria", 6.5244, 3.3792, "Africa"),
        ("Cairo", "Egypt", 30.0444, 31.2357, "Africa"),
        ("Casablanca", "Morocco", 33.5731, -7.5898, "Africa"),
        ("Sydney", "Australia", -33.8688, 151.2093, "Oceania"),
        ("Melbourne", "Australia", -37.8136, 144.9631, "Oceania"),
        ("Perth", "Australia", -31.9505, 115.8605, "Oceania"),
        ("Auckland", "New Zealand", -36.8485, 174.7633, "Oceania"),
    ]

    hub_cities = {"Frankfurt", "Amsterdam", "Ashburn", "Singapore", "Tokyo", "Paris", "London"}
    root_dns_ips = [
        "198.41.0.4",
        "199.9.14.201",
        "192.33.4.12",
        "199.7.91.13",
        "192.203.230.10",
        "192.5.5.241",
        "192.112.36.4",
        "198.97.190.53",
        "192.36.148.17",
        "192.58.128.30",
        "193.0.14.129",
        "199.7.83.42",
        "202.12.27.33",
    ]
    public_dns = ["8.8.8.8", "8.8.4.4", "1.1.1.1", "1.0.0.1", "9.9.9.9", "208.67.222.222", "208.67.220.220"]

    nodes: list[dict] = []

    seeds = [
        ("Google Public DNS", "8.8.8.8", "Google", "DNS", "Mountain View", "United States", 37.3860, -122.0838, "AS15169"),
        ("Cloudflare DNS", "1.1.1.1", "Cloudflare", "DNS", "Sydney", "Australia", -33.8688, 151.2093, "AS13335"),
        ("Quad9 DNS", "9.9.9.9", "Cloudflare", "DNS", "New York", "United States", 40.7128, -74.0060, "AS19281"),
        ("OpenDNS Resolver", "208.67.222.222", "Cloudflare", "DNS", "San Francisco", "United States", 37.7749, -122.4194, "AS36692"),
        ("DE-CIX Core", "80.81.192.1", "DE-CIX", "IXP", "Frankfurt", "Germany", 50.1109, 8.6821, "AS6695"),
        ("LINX Core", "195.66.224.1", "LINX", "IXP", "London", "United Kingdom", 51.5072, -0.1276, "AS5459"),
        ("AMS-IX Core", "80.249.208.1", "AMS-IX", "IXP", "Amsterdam", "Netherlands", 52.3676, 4.9041, "AS1200"),
        ("France-IX Core", "37.49.236.65", "France-IX", "IXP", "Paris", "France", 48.8566, 2.3522, "AS51706"),
    ]

    for i, seed in enumerate(seeds, start=1):
        name, ip, provider, typ, city, country, lat, lng, asn = seed
        nodes.append(
            {
                "id": f"node_{i:04d}",
                "name": name,
                "ip": ip,
                "provider": provider,
                "type": typ,
                "city": city,
                "country": country,
                "lat": lat,
                "lng": lng,
                "asn": asn,
                "is_hub": city in hub_cities,
            }
        )

    idx = len(nodes) + 1
    for i in range(target_size - len(nodes)):
        city, country, lat, lng, region = random.choice(cities)
        provider, asn = random.choice(providers)
        typ = random.choice(types)

        if provider in {"DE-CIX", "LINX", "AMS-IX", "France-IX"}:
            typ = "IXP"

        if typ == "Root DNS":
            ip = root_dns_ips[i % len(root_dns_ips)]
            provider = "Root DNS Consortium"
            asn = "AS3557"
        elif typ == "DNS" and i % 9 == 0:
            ip = public_dns[i % len(public_dns)]
        else:
            a = random.choice([23, 31, 34, 45, 52, 66, 72, 80, 91, 103, 104, 128, 129, 139, 146, 151, 157, 159, 172, 176, 185, 188, 193, 199, 203])
            b = random.randint(1, 254)
            c = random.randint(1, 254)
            d = random.randint(1, 254)
            ip = f"{a}.{b}.{c}.{d}"

        lat_j = max(min(lat + random.uniform(-0.6, 0.6), 82), -82)
        lng_j = ((lng + random.uniform(-0.6, 0.6) + 180) % 360) - 180

        nodes.append(
            {
                "id": f"node_{idx:04d}",
                "name": f"{provider} {typ} {city} #{idx}",
                "ip": ip,
                "provider": provider,
                "type": typ,
                "city": city,
                "country": country,
                "lat": round(lat_j, 6),
                "lng": round(lng_j, 6),
                "asn": asn,
                "is_hub": city in hub_cities,
                "region": region,
            }
        )
        idx += 1

    return nodes


def build_cables() -> list[dict]:
    return [
        {
            "name": "MAREA",
            "capacity_tbps": 200,
            "landing_points": [
                {"city": "Virginia Beach", "country": "USA", "lat": 36.8529, "lng": -75.9780},
                {"city": "Bilbao", "country": "Spain", "lat": 43.2630, "lng": -2.9350},
            ],
        },
        {
            "name": "SEA-ME-WE 5",
            "capacity_tbps": 24,
            "landing_points": [
                {"city": "Marseille", "country": "France", "lat": 43.2965, "lng": 5.3698},
                {"city": "Alexandria", "country": "Egypt", "lat": 31.2001, "lng": 29.9187},
                {"city": "Jeddah", "country": "Saudi Arabia", "lat": 21.4858, "lng": 39.1925},
                {"city": "Karachi", "country": "Pakistan", "lat": 24.8607, "lng": 67.0011},
                {"city": "Singapore", "country": "Singapore", "lat": 1.3521, "lng": 103.8198},
            ],
        },
        {
            "name": "SEA-ME-WE 6",
            "capacity_tbps": 126,
            "landing_points": [
                {"city": "Marseille", "country": "France", "lat": 43.2965, "lng": 5.3698},
                {"city": "Chania", "country": "Greece", "lat": 35.5138, "lng": 24.0180},
                {"city": "Mumbai", "country": "India", "lat": 19.0760, "lng": 72.8777},
                {"city": "Singapore", "country": "Singapore", "lat": 1.3521, "lng": 103.8198},
            ],
        },
        {
            "name": "FLAG Europe Asia",
            "capacity_tbps": 10,
            "landing_points": [
                {"city": "Porthcurno", "country": "United Kingdom", "lat": 50.0437, "lng": -5.6540},
                {"city": "Lisbon", "country": "Portugal", "lat": 38.7223, "lng": -9.1393},
                {"city": "Alexandria", "country": "Egypt", "lat": 31.2001, "lng": 29.9187},
                {"city": "Dubai", "country": "UAE", "lat": 25.2048, "lng": 55.2708},
                {"city": "Mumbai", "country": "India", "lat": 19.0760, "lng": 72.8777},
                {"city": "Hong Kong", "country": "Hong Kong", "lat": 22.3193, "lng": 114.1694},
            ],
        },
        {
            "name": "South Atlantic Cable System",
            "capacity_tbps": 40,
            "landing_points": [
                {"city": "Fortaleza", "country": "Brazil", "lat": -3.7319, "lng": -38.5267},
                {"city": "Recife", "country": "Brazil", "lat": -8.0476, "lng": -34.8770},
                {"city": "Luanda", "country": "Angola", "lat": -8.8390, "lng": 13.2894},
            ],
        },
        {
            "name": "Pacific Light Cable Network",
            "capacity_tbps": 120,
            "landing_points": [
                {"city": "Los Angeles", "country": "USA", "lat": 34.0522, "lng": -118.2437},
                {"city": "Taipei", "country": "Taiwan", "lat": 25.0330, "lng": 121.5654},
                {"city": "Hong Kong", "country": "Hong Kong", "lat": 22.3193, "lng": 114.1694},
            ],
        },
        {
            "name": "Dunant",
            "capacity_tbps": 250,
            "landing_points": [
                {"city": "Virginia Beach", "country": "USA", "lat": 36.8529, "lng": -75.9780},
                {"city": "Saint-Hilaire-de-Riez", "country": "France", "lat": 46.7206, "lng": -1.9427},
            ],
        },
        {
            "name": "Curie",
            "capacity_tbps": 72,
            "landing_points": [
                {"city": "Los Angeles", "country": "USA", "lat": 34.0522, "lng": -118.2437},
                {"city": "Valparaiso", "country": "Chile", "lat": -33.0472, "lng": -71.6127},
            ],
        },
    ]


def main() -> None:
    data_dir = Path(__file__).resolve().parents[1] / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    nodes = build_nodes(5000)
    cables = build_cables()

    (data_dir / "global_nodes.json").write_text(json.dumps(nodes, indent=2, ensure_ascii=True), encoding="utf-8")
    (data_dir / "submarine_cables_global.json").write_text(json.dumps(cables, indent=2, ensure_ascii=True), encoding="utf-8")

    print(f"Generated {len(nodes)} nodes and {len(cables)} cables")


if __name__ == "__main__":
    main()
