"""Standard checks for Bag check: service, tools, CLI, and API must agree (agent standard)."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from sqlalchemy import text

from bag_check import service
from bag_check.api import make_agent_spec
from bag_check.cli import main as cli_main
from bag_check.store import BagCheckStore
from bag_check.tools import build_tools
from sandbox_host.migrations import apply_agent_migrations
from sandbox_host.testing import memory_engine

AGENT_DIR = Path(__file__).resolve().parents[1]
GAME = {"score": 300, "found": 3, "missed": 0, "false_alarms": 1, "bags": 6, "single_energy": False}


@pytest.fixture
def engine():
    engine = memory_engine()
    apply_agent_migrations(engine, "bag-check", AGENT_DIR / "migrations")
    return engine


def test_service_records_and_ranks(engine):
    store = BagCheckStore(engine)
    service.record_score(store, "ann", **GAME)
    service.record_score(store, "ann", **{**GAME, "score": 500})
    assert service.leaderboard(store)[0] == {"username": "ann", "best": 500, "games": 2, "single_energy": False}


def test_service_rejects_bad_input_with_safe_messages(engine):
    store = BagCheckStore(engine)
    with pytest.raises(ValueError, match="Score"):
        service.record_score(store, "ann", **{**GAME, "score": 6000})
    with pytest.raises(ValueError, match="Bags"):
        service.record_score(store, "ann", **{**GAME, "bags": 9})
    with pytest.raises(ValueError, match="Limit"):
        service.leaderboard(store, limit=0)


def test_bc10_tools_are_read_only_with_typed_schemas(engine):
    tools = {t.name: t for t in build_tools(BagCheckStore(engine))}
    assert set(tools) == {"leaderboard"}
    assert tools["leaderboard"].parameters["properties"]["limit"]["type"] == "integer"
    assert "error" in tools["leaderboard"].handler({"limit": 0})


def test_bc10_chat_allowlist_is_read_only():
    spec = make_agent_spec()
    assert spec.cli.commands == ("leaderboard",) and spec.has_panel and spec.chat_tools is not None


def test_bc11_cli_prints_json_and_exit_codes(engine, capsys):
    service.record_score(BagCheckStore(engine), "ann", **GAME)
    assert cli_main(["leaderboard", "--limit", "5"], engine=engine) == 0
    envelope = json.loads(capsys.readouterr().out)
    assert envelope["ok"] is True and envelope["result"][0]["username"] == "ann"
    assert cli_main(["leaderboard", "--limit", "0"], engine=engine) == 1
    assert json.loads(capsys.readouterr().out)["ok"] is False
    assert cli_main(["nonsense"], engine=engine) == 2


def test_bc8_cli_purge_deletes_old_results(engine, capsys):
    store = BagCheckStore(engine)
    old = service.record_score(store, "ann", **GAME)
    stamp = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat()
    with engine.begin() as conn:
        conn.execute(text("UPDATE bag_check_scores SET created_at = :t WHERE id = :i"), {"t": stamp, "i": old["id"]})
    assert cli_main(["purge"], engine=engine) == 0
    assert json.loads(capsys.readouterr().out)["result"] == {"deleted": 1}
    assert service.leaderboard(store) == []


def test_bc12_api_tool_and_cli_agree_on_the_same_data(engine, capsys):
    from sandbox_host.app import create_app
    from sandbox_host.config import HostSettings
    from sandbox_host.testing import signed_in_client

    app = create_app(HostSettings.from_env({}), agents=[make_agent_spec()], engine=engine)
    client = signed_in_client(app, username="ann")
    client.post("/api/agents/bag-check/scores", json=GAME)
    api_rows = client.get("/api/agents/bag-check/leaderboard").json()["leaders"]
    tool_rows = {t.name: t for t in build_tools(BagCheckStore(engine))}["leaderboard"].handler({"limit": 10})["leaders"]
    cli_main(["leaderboard"], engine=engine)
    cli_rows = json.loads(capsys.readouterr().out)["result"]
    assert api_rows == tool_rows == cli_rows and api_rows[0]["best"] == 300
