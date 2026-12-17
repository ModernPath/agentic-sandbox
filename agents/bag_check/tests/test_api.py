"""API tests for Bag check (BC cases in specs/features/bag-check/test_plan.md). Offline, in-memory database."""

import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import text

from bag_check.api import make_agent_spec
from sandbox_host.app import create_app
from sandbox_host.config import HostSettings
from sandbox_host.testing import memory_engine, signed_in_client

BASE = "/api/agents/bag-check"
UI = Path(__file__).resolve().parents[1] / "ui"
GAME = {"score": 420, "found": 4, "missed": 1, "false_alarms": 2, "bags": 6, "single_energy": False}


def app_and_engine():
    engine = memory_engine()
    return create_app(HostSettings.from_env({}), agents=[make_agent_spec()], engine=engine), engine


def client(username="tester"):
    app, _ = app_and_engine()
    return signed_in_client(app, username=username)


def test_bc1_records_a_game_for_the_signed_in_user():
    c = client()
    response = c.post(f"{BASE}/scores", json=GAME)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "tester" and body["score"] == 420 and body["single_energy"] is False


def test_bc2_client_cannot_choose_the_username():
    c = client()
    body = c.post(f"{BASE}/scores", json={**GAME, "username": "someone-else"}).json()
    assert body["username"] == "tester"


def test_bc3_out_of_range_results_are_refused():
    c = client()
    for bad in ({"score": 99999}, {"found": -1}, {"bags": 0}, {"bags": 7}, {"false_alarms": 101}):
        response = c.post(f"{BASE}/scores", json={**GAME, **bad})
        assert response.status_code == 422, bad
        assert "Traceback" not in response.text


def test_bc4_leaderboard_has_one_row_per_user_best_first():
    app, _ = app_and_engine()
    alice = signed_in_client(app, username="alice")
    for s in (100, 300, 200):
        alice.post(f"{BASE}/scores", json={**GAME, "score": s})
    bob = signed_in_client(app, username="bob")
    bob.post(f"{BASE}/scores", json={**GAME, "score": 250, "single_energy": True})
    leaders = bob.get(f"{BASE}/leaderboard").json()["leaders"]
    assert [(r["username"], r["best"], r["games"]) for r in leaders] == [("alice", 300, 3), ("bob", 250, 1)]
    assert leaders[1]["single_energy"] is True


def test_bc5_ties_go_to_the_earlier_game():
    app, _ = app_and_engine()
    signed_in_client(app, username="first").post(f"{BASE}/scores", json=GAME)
    late = signed_in_client(app, username="second")
    late.post(f"{BASE}/scores", json=GAME)
    assert [r["username"] for r in late.get(f"{BASE}/leaderboard").json()["leaders"]] == ["first", "second"]


def test_bc6_limit_is_bounded():
    c = client()
    assert c.get(f"{BASE}/leaderboard?limit=0").status_code == 422
    assert c.get(f"{BASE}/leaderboard?limit=51").status_code == 422
    assert c.get(f"{BASE}/leaderboard?limit=50").status_code == 200


def test_bc7_results_older_than_30_days_are_deleted_on_record():
    app, engine = app_and_engine()
    c = signed_in_client(app)
    old = c.post(f"{BASE}/scores", json={**GAME, "score": 999}).json()
    stamp = (datetime.now(timezone.utc) - timedelta(days=31)).isoformat()
    with engine.begin() as conn:
        conn.execute(text("UPDATE bag_check_scores SET created_at = :t WHERE id = :i"), {"t": stamp, "i": old["id"]})
    c.post(f"{BASE}/scores", json={**GAME, "score": 10})
    assert [r["best"] for r in c.get(f"{BASE}/leaderboard").json()["leaders"]] == [10]


def test_bc9_panel_shows_the_top_score_and_a_play_link():
    c = client()
    c.post(f"{BASE}/scores", json=GAME)
    panel = c.get(f"{BASE}/panel").json()
    assert panel["metric"]["value"] == 420
    assert panel["items"][0]["title"] == "tester"
    assert panel["action"]["href"] == "/agents/bag-check/"


def test_bc14_recording_needs_sign_in():
    app, _ = app_and_engine()
    from fastapi.testclient import TestClient

    with TestClient(app) as anon:
        assert anon.post(f"{BASE}/scores", json=GAME, headers={"X-Sandbox-Request": "1"}).status_code == 401


def test_bc15_only_this_agents_tables_are_created():
    c = client()
    with c.app.state.engine.connect() as conn:
        names = {r[0] for r in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))}
    assert {n for n in names if n.startswith("bag_check")} == {"bag_check_scores"}


def test_bc13_page_is_served_and_safe():
    c = client()
    html = c.get("/agents/bag-check/").text
    assert "Bag check" in html and "/static/sandbox.js" in html and "Sandbox.api(" in html
    assert "innerHTML" not in html and "insertAdjacentHTML" not in html
    sources = re.findall(r'(?:src|href)\s*=\s*"([^"]+)"', html) + re.findall(r'"(https?://[^"]+)"', html)
    assert not [s for s in sources if s.startswith(("http://", "https://", "//"))], sources
    for path in ("vendor/three/three.module.min.js", "vendor/three/addons/loaders/GLTFLoader.js",
                 "vendor/three/addons/utils/BufferGeometryUtils.js", "vendor/three/LICENSE", "items.glb"):
        assert (UI / path).is_file(), path
    assert c.get("/agents/bag-check/items.glb").status_code == 200
