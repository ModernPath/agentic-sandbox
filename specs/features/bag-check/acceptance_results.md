# Acceptance results: Bag check

**Date:** 2026-12-17 · **Scope:** BC cases in [test_plan.md](test_plan.md)

## Automated

- Agent tests: **18 passed** (`PYTHONPATH=src:agents python -m pytest -q agents/bag_check/tests`), covering BC-1 to BC-15.
- Full suite without PostgreSQL: **422 passed, 68 skipped** (PostgreSQL-gated tests only).
- The page's module script passes `node --check`.

## Browser (BC-16, host running locally against a fresh SQLite database, one test user)

| Check | Result |
|---|---|
| Unsigned request to `/agents/bag-check/` redirects to sign-in | Pass |
| Page loads vendored three.js and `items.glb`; intro shows "Playing as" with the username | Pass |
| Conveyor, scanner, and dual-energy X-ray render; the X-ray builds up and shows the "Decide" phase | Pass |
| Missed items are marked on the monitor with their penalty | Pass |
| A full six-bag game ends on the score card; "Saved to the leaderboard." shows | Pass |
| The result appears on the end-card leaderboard and the `#leaderboard` presenter view under the username | Pass |
| The home deck lists Bag check | Pass |
| No console errors during the game | Pass |

## Not verified

- PostgreSQL: the migration and leaderboard query use portable SQL, but the PostgreSQL-gated suite was not run (no PostgreSQL container on this machine).
- A correct tap during the decide phase in this browser run (the tap landed after the phase ended). Scoring for hits was checked earlier on the standalone version of the game; the scoring code was not changed in the port.
- Several players at once and the presenter view's 5-second refresh with live changes.
- Phones and tablets on the host (the page layout was checked on a phone size in the standalone version only).
