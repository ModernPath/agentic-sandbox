"""Request models for Bag check. Types here; ranges in service.py. Extra fields (such as a username) are ignored."""

from pydantic import BaseModel, ConfigDict


class GameResult(BaseModel):
    model_config = ConfigDict(extra="ignore")

    score: int
    found: int
    missed: int
    false_alarms: int
    bags: int
    single_energy: bool = False
