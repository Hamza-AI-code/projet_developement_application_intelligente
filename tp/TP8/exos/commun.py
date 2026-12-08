"""Outils partagés par les scripts des exercices (à lancer depuis la racine du projet)."""
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from maintai.config import ROOT

SYMPTOMES = Literal["surchauffe", "vibration", "bruit", "fuite", "arret", "autre"]


def messages() -> list[str]:
    """Les 5 messages de messages.txt (lignes non vides)."""
    texte = (ROOT / "messages.txt").read_text(encoding="utf-8")
    return [ligne for ligne in texte.splitlines() if ligne.strip()]


def consigne(message: str, champ_symptome: str = "symptomes (liste)") -> str:
    """La même consigne que extraire_incident."""
    return (
        "Extrais l'incident de ce message de technicien. Réponds uniquement en JSON "
        f"avec les champs machine, {champ_symptome}, urgence (1 à 3), temperature_c.\n\n{message}"
    )


class IncidentUneCase(BaseModel):
    """Le formulaire d'origine (avant l'exercice 4) : une seule case symptome."""

    machine: str
    symptome: SYMPTOMES
    urgence: int = Field(ge=1, le=3)
    temperature_c: float | None = Field(default=None, ge=-20, le=150)


class Chrono:
    """with Chrono() as c: ... puis c.secondes"""

    def __enter__(self):
        self.debut = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.secondes = time.perf_counter() - self.debut
