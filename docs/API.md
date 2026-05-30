# API — Référence détaillée

Base URL en production : `https://atlas.informaclique.fr/api`
Base URL en local : `http://127.0.0.1:8000/api`

> Documentation OpenAPI interactive disponible sur `/docs` et `/redoc`.

---

## `GET /api/health`

Healthcheck non authentifié.

**Réponse 200**

```json
{ "status": "ok", "service": "internet-atlas-api" }
```

---

## `GET /api/nodes`

Retourne la liste des nœuds et le maillage de connexions.

**Query params**

| Nom     | Type   | Valeurs              | Défaut  | Description |
|---------|--------|----------------------|---------|-------------|
| `scale` | string | `small`/`medium`/`large` | `large` | Volume de nœuds à charger |

**Réponse 200**

```json
{
  "nodes": [
    {
      "id": "node_0001",
      "name": "Google Public DNS",
      "ip": "8.8.8.8",
      "provider": "Google",
      "type": "DNS",
      "city": "Mountain View",
      "country": "United States",
      "lat": 37.386,
      "lng": -122.0838,
      "asn": "AS15169",
      "is_hub": false
    }
  ],
  "connections": [
    {
      "source": "Google Public DNS",
      "target": "Cloudflare DNS",
      "source_id": "node_0001",
      "target_id": "node_0002",
      "intensity": 0.78,
      "category": "backbone"
    }
  ],
  "hubs": [ /* nœuds is_hub=true */ ]
}
```

`category` ∈ `{ "provider", "regional", "backbone", "traffic", "transit" }`.

---

## `GET /api/nodes/stats`

Statistiques agrégées sur l'échelle demandée.

```json
{
  "total_nodes": 4998,
  "active_connections": 2200,
  "countries_covered": 47
}
```

---

## `GET /api/nodes/cables`

Câbles sous-marins majeurs, segments inter-stations et points
d'atterrissage.

```json
{
  "cables": [
    {
      "name": "MAREA",
      "capacity_tbps": 200,
      "landing_points": [
        { "city": "Virginia Beach", "country": "USA", "lat": 36.8529, "lng": -75.978 },
        { "city": "Bilbao", "country": "Spain", "lat": 43.263, "lng": -2.935 }
      ]
    }
  ],
  "links":         [ /* segments name + capacity + start + end */ ],
  "landing_nodes": [ /* nœuds typés "Cable Landing"            */ ]
}
```

---

## `POST /api/lookup`

Résout un domaine ou une IP publique et retourne sa géolocalisation
ainsi que son ASN/ISP.

**Corps de requête**

```json
{ "query": "cloudflare.com" }
```

**Réponse 200**

```json
{
  "query": "cloudflare.com",
  "ip": "104.16.132.229",
  "domain": "cloudflare.com",
  "country": "United States",
  "city": "San Francisco",
  "latitude": 37.7621,
  "longitude": -122.3971,
  "provider": "Cloudflare, Inc.",
  "asn": "AS13335"
}
```

**Codes d'erreur**

| Code | Cas |
|------|-----|
| `422` | Query vide, format invalide, IP non publique |
| `404` | Résolution DNS impossible |
| `429` | Rate limit atteint (45 requêtes / 60 s par IP cliente) |

**Sécurité**

- regex domaine RFC 1035 (`DOMAIN_REGEX`) + `ipaddress.ip_address()`
- `is_public_ip()` rejette **privée / loopback / multicast / réservée**
- timeout DNS court (3 s lifetime, 2 s timeout)
- cache TTL **30 minutes** (réduit la charge sur ip-api / ipinfo)

---

## Modèles Pydantic

Définis dans [`backend/app/models.py`](../backend/app/models.py).

```python
class Node(BaseModel):
    name: str
    ip: str | None
    lat: float
    lng: float
    type: str
    provider: str
    country: str
    city: str | None
    asn: str | None
    ports: list[int]

class LookupRequest(BaseModel):
    query: str = Field(min_length=1, max_length=253)

class LookupResponse(BaseModel):
    query: str
    ip: str
    domain: str | None
    country: str | None
    city: str | None
    latitude: float | None
    longitude: float | None
    provider: str | None
    asn: str | None
```
