# Internet Atlas — Frontend (SPA buildée)

Ce dossier contient la **build de production** de la SPA React 3D
déployée sur <https://atlas.informaclique.fr>.

## Servir en local

```bash
python3 -m http.server 5173
# → http://127.0.0.1:5173
```

> En développement, configurez votre serveur pour proxifier les requêtes
> `/api/*` vers le backend FastAPI (`http://127.0.0.1:8000`).

## Contenu

| Fichier | Rôle |
|---------|------|
| `index.html` | Point d'entrée — SEO complet (OpenGraph, JSON-LD, sitemap…) |
| `favicon.svg` | Favicon vectoriel |
| `robots.txt` / `sitemap.xml` | Indexation SEO |
| `assets/index-*.js` | Bundle applicatif (logique React) |
| `assets/index-*.css` | Styles compilés (Tailwind + custom) |
| `assets/three-*.js` | Chunk three.js (~1,6 Mo non gzippé) |
| `assets/r3f-*.js` | Chunk @react-three/fiber |
| `assets/vendor-*.js` | React, react-dom et dépendances communes |

## Build d'origine

Le bundle a été généré via **Vite** en mode production avec splitting
manuel pour cacher long-terme les chunks lourds (three.js, r3f, vendor).

Les sources React ne sont pas encore committées dans ce dépôt
(voir la roadmap dans le [README racine](../README.md#roadmap)).
