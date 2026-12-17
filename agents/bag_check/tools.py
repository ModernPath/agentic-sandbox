"""Model-callable tools for Bag check. Read-only: the chat can show the leaderboard but never record or delete results.

Errors are returned as data ({"error": ...}), never raised into the model loop.
"""

from __future__ import annotations

from typing import Callable, Optional

from sandbox_blocks.tools import Tool, tool_from_function

from . import service


def build_tools(store, on_call: Optional[Callable[[str], None]] = None) -> list[Tool]:
    def leaderboard(limit: int = 10) -> dict:
        """Show the Bag check game leaderboard: each player's best score from the last 30 days, highest first.
        limit: how many players to show, 1 to 50."""
        return _safe(lambda: {"leaders": service.leaderboard(store, limit)})

    return [tool_from_function(leaderboard, on_call=on_call)]


def _safe(call):
    try:
        return call()
    except (ValueError, LookupError, RuntimeError) as error:
        return {"error": str(error)}
