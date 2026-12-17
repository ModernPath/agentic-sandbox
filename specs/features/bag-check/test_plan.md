# Test plan: Bag check

Offline: in-memory SQLite through the test kit, no network, no keys.

| ID | Behaviour | Case | Expected |
|---|---|---|---|
| BC-1 | B2 | POST a valid result | 201; stored with the session's username |
| BC-2 | B2 | Body contains `username: "someone-else"` | Ignored; stored under the session user |
| BC-3 | B3 | Score 99999, negative found, bags 0 or 7 | 422 with a short message |
| BC-4 | B4 | Two users, several games each | One row per user, best first, game counts right |
| BC-5 | B4 | Equal best scores | Earlier game ranks first |
| BC-6 | B4 | `limit=0` and `limit=51` | 422 |
| BC-7 | B5 | A result dated 31 days ago, then a new result | Old row deleted |
| BC-8 | B5 | CLI `purge` | Old rows deleted; JSON envelope with the count |
| BC-9 | B6 | `GET /panel` | Panel shape; metric is the top score; link to `/agents/bag-check/` |
| BC-10 | B7 | Chat tools | `leaderboard` tool with an integer `limit`; no write tools |
| BC-11 | B7 | CLI `leaderboard`, bad usage | JSON envelope; exit codes 0, 1, 2 |
| BC-12 | B7 | API, tool, and CLI leaderboards | Same rows |
| BC-13 | B8 | Static page check | Loads `/static/sandbox.js`; no `innerHTML` or `insertAdjacentHTML`; no `http(s)://` script, style, or font sources; vendored three.js files and `items.glb` exist |
| BC-14 | B2 | POST without sign-in | 401 (host guard) |
| BC-15 | — | Only `bag_check_` tables created | Pass |
| BC-16 | B1 | Browser check (manual, recorded) | Sign in, play a game, see the result on the leaderboard and the presenter view |

## Exit criteria

All automated cases pass with `python -m pytest -q` from the repository root. BC-16 is recorded in `acceptance_results.md`, with anything not checked listed as not verified.
