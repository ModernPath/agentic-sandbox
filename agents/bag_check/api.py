"""HTTP API for Bag check, mounted by the sandbox host at /api/agents/bag-check. Routes call service.py only."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from sandbox_host.errors import ServiceUnavailable
from sandbox_host.registry import AgentSpec, CliSpec

from . import service
from .models import GameResult
from .store import BagCheckStore
from .tools import build_tools

HERE = Path(__file__).resolve().parent
router = APIRouter()


def get_store(request: Request) -> BagCheckStore:
    engine = request.app.state.engine
    if engine is None:
        raise ServiceUnavailable("Storage is not configured. Set DATABASE_URL.")
    return BagCheckStore(engine)


@router.post("/scores", status_code=201)
def record_score(payload: GameResult, request: Request, store: BagCheckStore = Depends(get_store)) -> dict:
    try:  # the player is always the signed-in user, never a value from the request body
        return service.record_score(store, request.state.user["username"], **payload.model_dump())
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from None


@router.get("/leaderboard")
def leaderboard(limit: int = Query(default=10, ge=1, le=50), store: BagCheckStore = Depends(get_store)) -> dict:
    return {"leaders": service.leaderboard(store, limit)}


@router.get("/panel")
def panel_summary(store: BagCheckStore = Depends(get_store)) -> dict:
    return service.summary_panel(store)


def _chat_tools(ctx):
    return build_tools(BagCheckStore(ctx.engine))


def make_agent_spec() -> AgentSpec:
    return AgentSpec(
        name="bag-check",
        title="Bag check",
        description="X-ray baggage screening game with a dual-energy X-ray view and a team leaderboard.",
        router=router,
        migrations_dir=HERE / "migrations",
        ui_dir=HERE / "ui",
        has_panel=True,
        chat_tools=_chat_tools,
        cli=CliSpec(module="bag_check.cli", commands=("leaderboard",)),
    )
