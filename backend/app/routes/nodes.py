import json
import random
from collections import defaultdict
from pathlib import Path

from fastapi import APIRouter, Query

router = APIRouter(prefix="/nodes", tags=["nodes"])

BASE_DATA_DIR = Path(__file__).resolve().parents[2] / "data"
GLOBAL_NODES_FILE = BASE_DATA_DIR / "global_nodes.json"
CABLES_FILE = BASE_DATA_DIR / "submarine_cables_global.json"


def _read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


_EXTRA_INFRA = [
    ("Cloudflare", "CDN", [
        ("Lagos", "Nigeria", 6.52, 3.38), ("Nairobi", "Kenya", -1.29, 36.82),
        ("Cairo", "Egypt", 30.04, 31.24), ("Casablanca", "Morocco", 33.57, -7.59),
        ("Dubai", "UAE", 25.20, 55.27), ("Doha", "Qatar", 25.29, 51.53),
        ("Riyadh", "Saudi Arabia", 24.71, 46.67), ("Tel Aviv", "Israel", 32.08, 34.78),
        ("Bangkok", "Thailand", 13.76, 100.50), ("Jakarta", "Indonesia", -6.21, 106.85),
        ("Kuala Lumpur", "Malaysia", 3.14, 101.69), ("Manila", "Philippines", 14.60, 120.98),
        ("Ho Chi Minh", "Vietnam", 10.82, 106.63), ("Taipei", "Taiwan", 25.03, 121.57),
        ("Bucharest", "Romania", 44.43, 26.10), ("Warsaw", "Poland", 52.23, 21.01),
        ("Prague", "Czech Republic", 50.08, 14.44), ("Budapest", "Hungary", 47.50, 19.04),
        ("Athens", "Greece", 37.98, 23.73), ("Istanbul", "Turkey", 41.01, 28.98),
        ("Lima", "Peru", -12.05, -77.04), ("Bogota", "Colombia", 4.71, -74.07),
        ("Santiago", "Chile", -33.45, -70.67), ("Buenos Aires", "Argentina", -34.60, -58.38),
        ("Mexico City", "Mexico", 19.43, -99.13), ("Montreal", "Canada", 45.50, -73.57),
    ]),
    ("Akamai", "CDN", [
        ("Hamburg", "Germany", 53.55, 9.99), ("Milan", "Italy", 45.46, 9.19),
        ("Stockholm", "Sweden", 59.33, 18.07), ("Oslo", "Norway", 59.91, 10.75),
        ("Helsinki", "Finland", 60.17, 24.94), ("Dublin", "Ireland", 53.35, -6.26),
        ("Lisbon", "Portugal", 38.72, -9.14), ("Vienna", "Austria", 48.21, 16.37),
        ("Zurich", "Switzerland", 47.38, 8.54), ("Copenhagen", "Denmark", 55.68, 12.57),
        ("Osaka", "Japan", 34.69, 135.50), ("Chennai", "India", 13.08, 80.27),
        ("Hyderabad", "India", 17.39, 78.49), ("Pune", "India", 18.52, 73.86),
        ("Auckland", "New Zealand", -36.85, 174.76), ("Perth", "Australia", -31.95, 115.86),
        ("Johannesburg", "South Africa", -26.20, 28.04), ("Accra", "Ghana", 5.60, -0.19),
    ]),
    ("AWS", "Cloud", [
        ("Bahrain", "Bahrain", 26.07, 50.56), ("Cape Town", "South Africa", -33.92, 18.42),
        ("Hyderabad", "India", 17.39, 78.49), ("Melbourne", "Australia", -37.81, 144.96),
        ("Osaka", "Japan", 34.69, 135.50), ("Jakarta", "Indonesia", -6.21, 106.85),
        ("Zurich", "Switzerland", 47.38, 8.54), ("Milan", "Italy", 45.46, 9.19),
        ("Tel Aviv", "Israel", 32.08, 34.78), ("Calgary", "Canada", 51.05, -114.07),
        ("Queretaro", "Mexico", 20.59, -100.39), ("Hong Kong", "China", 22.32, 114.17),
    ]),
    ("Azure", "Cloud", [
        ("Pune", "India", 18.52, 73.86), ("Chennai", "India", 13.08, 80.27),
        ("Osaka", "Japan", 34.69, 135.50), ("Johannesburg", "South Africa", -26.20, 28.04),
        ("Doha", "Qatar", 25.29, 51.53), ("Warsaw", "Poland", 52.23, 21.01),
        ("Milan", "Italy", 45.46, 9.19), ("Gavle", "Sweden", 60.67, 17.14),
        ("Campinas", "Brazil", -22.91, -47.06), ("Santiago", "Chile", -33.45, -70.67),
    ]),
    ("GCP", "Cloud", [
        ("Delhi", "India", 28.61, 77.21), ("Melbourne", "Australia", -37.81, 144.96),
        ("Santiago", "Chile", -33.45, -70.67), ("Doha", "Qatar", 25.29, 51.53),
        ("Warsaw", "Poland", 52.23, 21.01), ("Turin", "Italy", 45.07, 7.69),
        ("Berlin", "Germany", 52.52, 13.41), ("Madrid", "Spain", 40.42, -3.70),
        ("Johannesburg", "South Africa", -26.20, 28.04), ("Tel Aviv", "Israel", 32.08, 34.78),
    ]),
    ("OVHcloud", "Hosting", [
        ("Roubaix", "France", 50.69, 3.17), ("Gravelines", "France", 50.99, 2.13),
        ("Strasbourg", "France", 48.57, 7.75), ("London", "UK", 51.51, -0.13),
        ("Frankfurt", "Germany", 50.11, 8.68), ("Warsaw", "Poland", 52.23, 21.01),
        ("Sydney", "Australia", -33.87, 151.21), ("Singapore", "Singapore", 1.35, 103.82),
        ("Mumbai", "India", 19.08, 72.88), ("Montreal", "Canada", 45.50, -73.57),
    ]),
    ("Hetzner", "Hosting", [
        ("Falkenstein", "Germany", 50.47, 12.37), ("Nuremberg", "Germany", 49.45, 11.08),
        ("Helsinki", "Finland", 60.17, 24.94), ("Ashburn", "USA", 39.04, -77.49),
        ("Hillsboro", "USA", 45.52, -122.99), ("Singapore", "Singapore", 1.35, 103.82),
    ]),
    ("DigitalOcean", "Cloud", [
        ("Bangalore", "India", 12.97, 77.59), ("Toronto", "Canada", 43.65, -79.38),
        ("Amsterdam", "Netherlands", 52.37, 4.90), ("London", "UK", 51.51, -0.13),
        ("Frankfurt", "Germany", 50.11, 8.68), ("San Francisco", "USA", 37.77, -122.42),
        ("Sydney", "Australia", -33.87, 151.21),
    ]),
    ("Fastly", "CDN", [
        ("Dallas", "USA", 32.78, -96.80), ("Chicago", "USA", 41.88, -87.63),
        ("Seattle", "USA", 47.61, -122.33), ("Denver", "USA", 39.74, -104.99),
        ("Miami", "USA", 25.76, -80.19), ("London", "UK", 51.51, -0.13),
        ("Paris", "France", 48.86, 2.35), ("Tokyo", "Japan", 35.68, 139.65),
        ("Osaka", "Japan", 34.69, 135.50), ("Sydney", "Australia", -33.87, 151.21),
        ("Sao Paulo", "Brazil", -23.55, -46.64),
    ]),
    ("Equinix", "IXP", [
        ("Dallas", "USA", 32.78, -96.80), ("Chicago", "USA", 41.88, -87.63),
        ("Silicon Valley", "USA", 37.39, -122.08), ("Washington DC", "USA", 38.91, -77.04),
        ("New York", "USA", 40.71, -74.01), ("London", "UK", 51.51, -0.13),
        ("Amsterdam", "Netherlands", 52.37, 4.90), ("Frankfurt", "Germany", 50.11, 8.68),
        ("Paris", "France", 48.86, 2.35), ("Tokyo", "Japan", 35.68, 139.65),
        ("Singapore", "Singapore", 1.35, 103.82), ("Hong Kong", "China", 22.32, 114.17),
        ("Sydney", "Australia", -33.87, 151.21), ("Sao Paulo", "Brazil", -23.55, -46.64),
        ("Dubai", "UAE", 25.20, 55.27), ("Mumbai", "India", 19.08, 72.88),
    ]),
    ("Lumen", "IXP", [
        ("Atlanta", "USA", 33.75, -84.39), ("Seattle", "USA", 47.61, -122.33),
        ("Phoenix", "USA", 33.45, -112.07), ("Minneapolis", "USA", 44.98, -93.27),
        ("Denver", "USA", 39.74, -104.99), ("St Louis", "USA", 38.63, -90.20),
        ("London", "UK", 51.51, -0.13), ("Amsterdam", "Netherlands", 52.37, 4.90),
        ("Frankfurt", "Germany", 50.11, 8.68), ("Tokyo", "Japan", 35.68, 139.65),
        ("Hong Kong", "China", 22.32, 114.17), ("Singapore", "Singapore", 1.35, 103.82),
    ]),
    ("Alibaba Cloud", "Cloud", [
        ("Shanghai", "China", 31.23, 121.47), ("Beijing", "China", 39.90, 116.41),
        ("Shenzhen", "China", 22.54, 114.06), ("Hangzhou", "China", 30.27, 120.15),
        ("Qingdao", "China", 36.07, 120.38), ("Chengdu", "China", 30.57, 104.07),
        ("Jakarta", "Indonesia", -6.21, 106.85), ("Kuala Lumpur", "Malaysia", 3.14, 101.69),
        ("Mumbai", "India", 19.08, 72.88), ("Dubai", "UAE", 25.20, 55.27),
        ("London", "UK", 51.51, -0.13), ("Frankfurt", "Germany", 50.11, 8.68),
    ]),
    ("Tencent Cloud", "Cloud", [
        ("Guangzhou", "China", 23.13, 113.26), ("Shanghai", "China", 31.23, 121.47),
        ("Beijing", "China", 39.90, 116.41), ("Nanjing", "China", 32.06, 118.80),
        ("Chongqing", "China", 29.43, 106.91), ("Bangkok", "Thailand", 13.76, 100.50),
        ("Seoul", "South Korea", 37.57, 126.98), ("Tokyo", "Japan", 35.68, 139.65),
        ("Singapore", "Singapore", 1.35, 103.82), ("Frankfurt", "Germany", 50.11, 8.68),
    ]),
]


def _generate_extra_nodes(start_id: int) -> list[dict]:
    nodes = []
    idx = start_id
    for provider, ntype, cities in _EXTRA_INFRA:
        for city, country, lat, lng in cities:
            idx += 1
            nodes.append({
                "id": f"extra_{idx:05d}",
                "name": f"{provider} {city}",
                "ip": f"198.19.{(idx // 256) % 256}.{idx % 256}",
                "provider": provider,
                "type": ntype,
                "city": city,
                "country": country,
                "lat": lat + (idx % 7) * 0.01,
                "lng": lng + (idx % 5) * 0.01,
                "asn": f"AS{10000 + idx}",
                "is_hub": ntype == "IXP",
            })
    return nodes


def _load_nodes() -> list[dict]:
    base = _read_json(GLOBAL_NODES_FILE)
    extra = _generate_extra_nodes(len(base))
    return base + extra


def _load_cables() -> list[dict]:
    return _read_json(CABLES_FILE)


def _select_nodes(nodes: list[dict], scale: str) -> list[dict]:
    if scale == "large":
        return nodes
    if scale == "medium":
        return nodes[:2200]
    return nodes[:900]


def _build_connections(nodes: list[dict], target_count: int = 2200) -> list[dict]:
    if not nodes:
        return []

    rng = random.Random(17)
    by_provider: defaultdict[str, list[dict]] = defaultdict(list)
    by_region: defaultdict[str, list[dict]] = defaultdict(list)
    hubs: list[dict] = []

    for node in nodes:
        by_provider[node.get("provider", "Unknown")].append(node)
        by_region[node.get("region", "Unknown")].append(node)
        if node.get("is_hub"):
            hubs.append(node)

    connections: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()

    def add_link(source: dict, target_node: dict, intensity: float, category: str) -> None:
        if source["id"] == target_node["id"]:
            return

        pair = tuple(sorted((source["id"], target_node["id"])))
        if pair in seen_pairs:
            return

        seen_pairs.add(pair)
        connections.append(
            {
                "source": source["name"],
                "target": target_node["name"],
                "source_id": source["id"],
                "target_id": target_node["id"],
                "intensity": round(intensity, 2),
                "category": category,
            }
        )

    # Provider mesh
    for provider_nodes in by_provider.values():
        if len(provider_nodes) < 2:
            continue
        local_links = min(max(4, len(provider_nodes) // 2), 120)
        for _ in range(local_links):
            source = rng.choice(provider_nodes)
            target = rng.choice(provider_nodes)
            add_link(source, target, rng.uniform(0.45, 0.85), "provider")

    # Regional backbone
    for region_nodes in by_region.values():
        if len(region_nodes) < 2:
            continue
        local_links = min(max(10, len(region_nodes) // 2), 240)
        for _ in range(local_links):
            source = rng.choice(region_nodes)
            target = rng.choice(region_nodes)
            add_link(source, target, rng.uniform(0.35, 0.75), "regional")

    # Intercontinental via hubs
    if hubs:
        for _ in range(min(target_count, len(hubs) * 12)):
            source = rng.choice(hubs)
            target_node = rng.choice(nodes)
            add_link(source, target_node, rng.uniform(0.65, 1.0), "backbone")

    # Fill remaining
    while len(connections) < min(target_count, len(nodes) * 3):
        source = rng.choice(nodes)
        target_node = rng.choice(nodes)
        category = "traffic" if rng.random() > 0.3 else "transit"
        add_link(source, target_node, rng.uniform(0.3, 0.95), category)

    return connections


@router.get("")
def get_nodes(scale: str = Query(default="large", pattern="^(small|medium|large)$")):
    all_nodes = _load_nodes()
    nodes = _select_nodes(all_nodes, scale)
    connections = _build_connections(nodes)

    return {
        "nodes": nodes,
        "connections": connections,
        "hubs": [
            {
                "id": node["id"],
                "name": node["name"],
                "city": node.get("city"),
                "country": node.get("country"),
                "lat": node.get("lat"),
                "lng": node.get("lng"),
            }
            for node in nodes
            if node.get("is_hub")
        ],
    }


@router.get("/stats")
def get_stats(scale: str = Query(default="large", pattern="^(small|medium|large)$")):
    all_nodes = _load_nodes()
    nodes = _select_nodes(all_nodes, scale)
    connections = _build_connections(nodes)
    countries = {item.get("country") for item in nodes if item.get("country")}

    return {
        "total_nodes": len(nodes),
        "active_connections": len(connections),
        "countries_covered": len(countries),
    }


@router.get("/cables")
def get_submarine_cables():
    cables = _load_cables()
    cable_links = []
    landing_nodes = []

    for cable in cables:
        points = cable.get("landing_points", [])
        for i in range(len(points) - 1):
            start = points[i]
            end = points[i + 1]
            cable_links.append(
                {
                    "name": cable.get("name"),
                    "capacity_tbps": cable.get("capacity_tbps"),
                    "start": start,
                    "end": end,
                }
            )

        for p in points:
            landing_nodes.append(
                {
                    "name": f"{cable.get('name')} - {p.get('city')}",
                    "city": p.get("city"),
                    "country": p.get("country"),
                    "lat": p.get("lat"),
                    "lng": p.get("lng"),
                    "type": "Cable Landing",
                    "provider": cable.get("name"),
                }
            )

    return {"cables": cables, "links": cable_links, "landing_nodes": landing_nodes}
