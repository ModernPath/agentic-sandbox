"""Use cases for Bag check. The API, the chat tool, and the CLI all call these functions.

Rules live here: result ranges, the leaderboard, and the 30-day retention.
Errors are ValueError with a message that is safe to show.
"""

from __future__ import annotations

from datetime import timedelta

from sandbox_host.panels import panel

from .store import now

RETENTION_DAYS = 30
SCORE_RANGE = (-2000, 5000)
COUNT_RANGE = (0, 100)
BAGS_RANGE = (1, 6)
LIMIT_RANGE = (1, 50)
PLAY_HREF = "/agents/bag-check/"


def _int_in(name: str, value, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be a whole number from {low} to {high}")
    return value


def _cutoff():
    return now() - timedelta(days=RETENTION_DAYS)


def purge(store) -> dict:
    """Delete results older than the retention window."""
    return {"deleted": store.delete_before(_cutoff())}


def record_score(store, username: str, *, score, found, missed, false_alarms, bags, single_energy) -> dict:
    username = (username or "").strip()
    if not username:
        raise ValueError("A signed-in user is required")
    result = {
        "score": _int_in("Score", score, *SCORE_RANGE),
        "found": _int_in("Found", found, *COUNT_RANGE),
        "missed": _int_in("Missed", missed, *COUNT_RANGE),
        "false_alarms": _int_in("False alarms", false_alarms, *COUNT_RANGE),
        "bags": _int_in("Bags", bags, *BAGS_RANGE),
        "single_energy": 1 if single_energy is True else 0,
    }
    purge(store)
    row = store.add(username, result, now())
    return {**row, "single_energy": bool(row["single_energy"])}


def leaderboard(store, limit: int = 10) -> list[dict]:
    """Each player's best score in the retention window, highest first; ties go to the earlier game."""
    limit = _int_in("Limit", limit, *LIMIT_RANGE)
    best: dict[str, dict] = {}
    for row in store.since(_cutoff()):  # oldest first, so a later equal score never replaces an earlier one
        entry = best.setdefault(row["username"], {"username": row["username"], "best": None, "games": 0,
                                                  "single_energy": False, "_at": ""})
        entry["games"] += 1
        if entry["best"] is None or row["score"] > entry["best"]:
            entry.update(best=row["score"], single_energy=bool(row["single_energy"]), _at=row["created_at"])
    ranked = sorted(best.values(), key=lambda e: (-e["best"], e["_at"]))
    return [{k: v for k, v in e.items() if k != "_at"} for e in ranked[:limit]]


def summary_panel(store) -> dict:
    leaders = leaderboard(store, limit=3)
    return panel(
        "Bag check",
        metric={"label": "Top score, last 30 days", "value": leaders[0]["best"] if leaders else 0},
        items=[{"title": e["username"], "meta": f"{e['best']} points · {e['games']} games", "href": PLAY_HREF}
               for e in leaders],
        empty="No games yet. Be the first screener.",
        action={"label": "Play", "href": PLAY_HREF},
    )
