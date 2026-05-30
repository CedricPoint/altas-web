# Internet Atlas — Backend (FastAPI)

API REST qui alimente le globe 3D d'<https://atlas.informaclique.fr>.

## Endpoints exposés

| Méthode | Route | Description |
|---------|-------|-------------|
| `GET`   | `/`                        | Métadonnées du service |
| `GET`   | `/api/health`              | Healthcheck |
| `GET`   | `/api/nodes?scale=`        | Nœuds + connexions (`small`/`medium`/`large`) |
| `GET`   | `/api/nodes/stats?scale=`  | Statistiques agrégées |
| `GET`   | `/api/nodes/cables`        | Câbles sous-marins |
| `POST`  | `/api/lookup`              | Lookup IP / domaine (rate-limited) |

Documentation interactive : `/docs` (Swagger UI) et `/redoc`.

## Lancement local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Variables d'environnement

Voir [`../.env.example`](../.env.example) à la racine du dépôt.

| Variable | Rôle |
|----------|------|
| `GEOLITE2_DB` | Chemin du MaxMind GeoLite2-City.mmdb (sinon fallback API publique) |
| `CORS_ALLOW_ORIGINS` | Origines CORS (à restreindre en production) |
| `RATE_LIMIT_MAX_REQUESTS` | Requêtes max / fenêtre sur `/api/lookup` |
| `RATE_LIMIT_WINDOW_SECONDS` | Fenêtre glissante (secondes) |

## Sécurité

- Validation **stricte** côté serveur : regex domaine + `ipaddress.ip_address()`
- Rejet automatique des IP privées / réservées / loopback / multicast
- Rate limiting par IP (`RateLimitMiddleware`)
- Cache TTL local (30 min) sur les lookups
- Timeouts DNS courts (3 s lifetime)
- Aucun secret committé — `.env` ignoré

## Régénération des datasets

```bash
python scripts/generate_datasets.py
# ⇒ data/global_nodes.json (≈ 5 000 nœuds, déterministe)
# ⇒ data/submarine_cables_global.json (câbles principaux)
```

## Tests rapides

```bash
curl http://127.0.0.1:8000/api/health
curl 'http://127.0.0.1:8000/api/nodes?scale=small' | jq '.nodes | length'
curl -X POST http://127.0.0.1:8000/api/lookup \
     -H 'Content-Type: application/json' \
     -d '{"query":"informaclique.fr"}'
```
