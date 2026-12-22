"""API MaintAI : expose le modèle de prédiction de panne.

Lancement : uvicorn maintai.api.main:app --reload
"""
import time
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from maintai import __version__
from maintai.api.schemas import HealthOut, MessageIn, PredictionOut, SensorReading
from maintai.api.security import require_api_key
from maintai.config import get_settings
from maintai.llm import LLM, Incident, extraire_incident, ollama_incident
from maintai.monitoring import RequestStats, log_prediction, logger
from maintai.predict import Predictor

state: dict = {}
stats = RequestStats()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Le modèle est chargé une seule fois, au démarrage, et non à chaque requête
    try:
        state["predictor"] = Predictor.load(get_settings())
    except FileNotFoundError:
        state["predictor"] = None  # l'API démarre quand même ; /health le signale
    yield
    state.clear()


app = FastAPI(
    title="MaintAI API",
    version=__version__,
    description="Prédiction de panne à partir de relevés de capteurs.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)



@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Chaque requête : une ligne dans le journal et un passage dans les compteurs."""
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        stats.record(status, duration_ms)
        logger.info("%s %s %d %.1f ms", request.method, request.url.path, status, duration_ms)


router = APIRouter(prefix="/v1", dependencies=[Depends(require_api_key)])


@app.get("/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(status="ok", model_loaded=state.get("predictor") is not None, version=__version__)


@app.get("/stats")
def get_stats() -> dict:
    """Compteurs depuis le démarrage : nombre de requêtes, erreurs 5xx, durée moyenne."""
    return stats.summary()


@router.post("/predict", response_model=PredictionOut)
def predict(reading: SensorReading) -> PredictionOut:
    predictor = state.get("predictor")
    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez python -m maintai.train puis redémarrez l'API",
        )
    values = reading.model_dump()
    result = predictor.predict(values)
    log_prediction(get_settings().predictions_log, values, result)
    return PredictionOut(**result)


def get_llm_incident():
    return ollama_incident


@router.post("/incident", response_model=Incident)
def incident(body: MessageIn, llm: Annotated[LLM, Depends(get_llm_incident)]):
    """Extrait un incident après authentification, avec une seule relance."""
    try:
        return extraire_incident(body.message, llm)
    except ValueError as exc:
        raise HTTPException(502, "Réponse du modèle invalide") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(503, "Serveur Ollama indisponible") from exc


app.include_router(router)
