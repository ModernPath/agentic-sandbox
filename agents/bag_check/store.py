"""Storage for Bag check: game results in bag_check_scores. Bound parameters only."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import text

from sandbox_host.records import fetch_one, insert

TABLE = "bag_check_scores"
WINDOW_ROWS = 5000  # most results ever read for one leaderboard; retention keeps the table far below this


def now() -> datetime:
    return datetime.now(timezone.utc)


class BagCheckStore:
    def __init__(self, engine):
        self.engine = engine

    def add(self, username: str, result: dict, at: datetime) -> dict:
        row = {"id": str(uuid.uuid4()), "username": username, **result, "created_at": at.isoformat()}
        insert(self.engine, TABLE, row)
        return fetch_one(self.engine, TABLE, {"id": row["id"]})

    def since(self, cutoff: datetime) -> list[dict]:
        with self.engine.connect() as conn:
            rows = conn.execute(text(
                "SELECT username, score, single_energy, created_at FROM bag_check_scores"
                " WHERE created_at >= :cutoff ORDER BY created_at ASC LIMIT :n"),
                {"cutoff": cutoff.isoformat(), "n": WINDOW_ROWS}).mappings().all()
        return [dict(r) for r in rows]

    def delete_before(self, cutoff: datetime) -> int:
        with self.engine.begin() as conn:
            return conn.execute(text("DELETE FROM bag_check_scores WHERE created_at < :cutoff"),
                                {"cutoff": cutoff.isoformat()}).rowcount or 0
