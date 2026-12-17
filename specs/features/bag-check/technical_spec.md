# Technical spec: Bag check

## Data model

One table, `bag_check_scores` (migration `0001_scores.sql`, with a rollback file):

| Column | Type | Notes |
|---|---|---|
| `id` | TEXT PK | UUID |
| `username` | TEXT | From the session (`request.state.user["username"]`), never from the request body |
| `score` | INTEGER | −2000 to 5000 |
| `found`, `missed`, `false_alarms` | INTEGER | 0 to 100 |
| `bags` | INTEGER | 1 to 6 |
| `single_energy` | INTEGER | 0 or 1 |
| `created_at` | TEXT | ISO-8601 UTC; indexed for retention |

## API (`/api/agents/bag-check`)

| Method | Path | Body or query | Result |
|---|---|---|---|
| POST | `/scores` | `{score, found, missed, false_alarms, bags, single_energy}` | 201, the stored result |
| GET | `/leaderboard` | `limit` (1–50, default 10) | `{"leaders": [{username, best, games, single_energy}]}` |
| GET | `/panel` | | Panel contract (`sandbox_host.panels.panel`) |

Validation lives in `service.py` (ranges) and `models.py` (types; extra fields are ignored, so a client `username` has no effect). `service.record_score` purges rows older than `RETENTION_DAYS = 30` before inserting.

## Leaderboard query

Best score per user: the rows are read newest-first within the retention window (at most a few thousand) and reduced in Python: per username, the highest score, the earliest time for a tie, and the game count. This keeps the SQL portable between SQLite (tests) and PostgreSQL (hosting) without window functions.

## Game page

- `ui/index.html` loads `/static/sandbox.css` and `/static/sandbox.js`. Requests go through `Sandbox.api`; DOM is built with `Sandbox.el` or `textContent`. No `innerHTML`.
- three.js r170 (MIT) is vendored: `ui/vendor/three/three.module.min.js`, `addons/loaders/GLTFLoader.js`, `addons/utils/BufferGeometryUtils.js`, mapped with an import map. Its licence is in `ui/vendor/three/LICENSE`.
- `ui/items.glb` holds the suitcase and items, modelled in Blender (script in `ui/source/build_items.py`). Each mesh carries glTF extras `m` (`o` organic, `a` light metal, `s` steel) and `d` (density); each item node carries `kind`, `label`, and `target`.
- **X-ray rendering.** Each bag is rendered once from above into a half-float target with additive blending: back faces add their view depth and front faces subtract it, per material channel, giving thickness × density per pixel. A screen shader turns that into low- and high-energy transmission. The low/high ratio picks the colour (orange organic, green light metal, blue metal) and transmission the brightness. Single energy shows low-energy transmission in grey. Depths are offset by a reference depth so half-float precision holds.
- Hit testing uses each item's top-down bounding box in bag coordinates.

## Decisions

- **Sign-in required, no public route.** Players need sandbox accounts. For a session with guests, the operator creates short-lived accounts with `python -m sandbox_host.users create` and disables them afterwards.
- **Username, not a nickname.** The leaderboard shows the sandbox username, so no extra personal data is collected.
- **No model calls.** The agent needs no `sandbox_blocks` provider, so it adds no configuration.
