"""FastAPI service.   uvicorn scamshield.api:app --reload"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__, config
from .engine import ScamShield
from .scenarios import SCENARIOS


class ScoreRequest(BaseModel):
    request_type: Literal["pay", "collect"] = "pay"
    amount: float = Field(gt=0, le=10_000_000, description="Amount in INR")
    avg_amount: float = Field(default=1000.0, gt=0, description="User's typical payment size in INR")
    payee_is_new: bool = False
    payee_age_days: int = Field(default=365, ge=0)
    hour: int = Field(default=12, ge=0, le=23)
    velocity_1h: int = Field(default=0, ge=0, description="Payment requests received in the last hour")
    device_changed: bool = False
    note: str = Field(default="", max_length=300)
    lang: Literal["en", "ta", "hi"] = "en"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = ScamShield()
    yield


app = FastAPI(
    title="ScamShield",
    version=__version__,
    description="Real-time pre-payment scam detection with plain-language explanations.",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/scenarios")
def scenarios():
    return SCENARIOS


@app.post("/score")
def score(req: ScoreRequest):
    payload = req.model_dump()
    lang = payload.pop("lang")
    return app.state.engine.score(payload, lang=lang)


# Demo UI (mounted last so it does not shadow the API routes).
app.mount("/", StaticFiles(directory=config.WEB_DIR, html=True), name="web")
