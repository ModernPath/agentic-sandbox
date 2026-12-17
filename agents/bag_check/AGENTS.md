# AGENTS.md — Bag Check

Rules for AI agents and developers working on this agent. The repository-wide rules are in the root `AGENTS.md` and `docs/agent-development.md`; read them first.

## What this agent is

A training game for X-ray detection sessions. Players screen suitcases on a 3D conveyor and tap forbidden items on a dual-energy X-ray image. Each finished game is recorded for the signed-in user, and a leaderboard shows each player's best score for 30 days. Spec: `specs/features/bag-check/`.

## Layout (the standard)

| File | Role | Rule |
|---|---|---|
| `service.py` | Use cases and business rules | The only place rules live. No HTTP, no printing. |
| `store.py` | Persistence through `sandbox_host.records` | Table names start with `bag_check_`. Values are bound, never formatted into SQL. |
| `tools.py` | Model-callable tools | One tool per service action; typed parameters; errors returned as data. |
| `cli.py` | Command line with JSON output | One subcommand per action; exit 0/1/2; the subagent entry point. |
| `api.py` | HTTP routes | Calls `service` only; maps errors to status codes. |
| `migrations/` | Schema changes | Additive `NNNN_name.sql`; a `NNNN_name.down.sql` when the rollback is safe. Never edit an applied file. |
| `ui/index.html` | Page | Uses `/static/sandbox.css` and `/static/sandbox.js`; unsafe requests through `Sandbox.api`; DOM built with `Sandbox.el` or `textContent`, never `innerHTML`. |
| `ui/vendor/three/` | three.js r170 (MIT), vendored | Do not load it from a CDN. Upgrade by replacing the files from the npm package and keeping `LICENSE`. |
| `ui/items.glb`, `ui/source/build_items.py` | 3D models | Rebuild with `blender -b --factory-startup -P ui/source/build_items.py -- ui/items.glb`. Mesh extras `m` and `d` drive the X-ray colours. |
| `tests/` | Tests | Offline. `test_standard.py` checks that API, tools, and CLI agree. |

## Adding an action (the usual change)

1. Write the failing test in `tests/` for the behaviour (service first, then tool, CLI, and API).
2. Add the function in `service.py` with validation and a safe error message.
3. Expose it in `tools.py` (typed parameters, a docstring the model can read).
4. Expose it in `cli.py` (a subcommand that prints JSON).
5. Expose it in `api.py` (a route that calls the service).
6. Run `python -m pytest -q` from the repository root with `PYTHONPATH=src:agents`.

## Adding a migration

1. Create the next number: `migrations/0002_<what>.sql`. Use the `bag_check_` prefix for new tables.
2. Add `migrations/0002_<what>.down.sql` if the change can be reverted safely.
3. Do not edit an applied migration. Check with `python -m sandbox_host.migrate status --app sandbox_app`.
4. Test the migration on PostgreSQL before it reaches a client database.

## Agent-specific rules

- The player is always `request.state.user["username"]`. Never accept a username from the request body.
- The chat tool and the CLI allowlist are read-only (`leaderboard`). `purge` is for operators.
- Game results are kept 30 days (`service.RETENTION_DAYS`). Changing this changes the spec's personal-data decision.

## Rules that the tests enforce

- Every route requires sign-in; do not add public routes.
- The UI sends `X-Sandbox-Request: 1` on every unsafe request (the shared kit does this).
- Model and search calls go through `sandbox_blocks` (`Settings.from_env()`); never import a provider SDK here.
- Errors shown to people or to the model are short and safe: no stack traces, keys, or raw provider text.
- Personal data is not stored unless the spec says why and how long it is kept.

## Verify before you finish

- `PYTHONPATH=src:agents python -m pytest -q agents/bag_check/tests`
- Full suite from the repository root: `python -m pytest -q`
- Start the host and check the page in a browser: sign in, use the main flow, sign out.
- Record the result in `specs/features/bag-check/acceptance_results.md`.
