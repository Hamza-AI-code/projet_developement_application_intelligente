"""Exercice 4 : une liste de symptômes, d'abord min_length=1 seul, puis avec max_length=3.

Usage : python exos/ex4.py
"""
import json

from pydantic import BaseModel, Field, ValidationError

from commun import SYMPTOMES, Chrono, consigne, messages
from maintai.llm import ollama


class SansLimite(BaseModel):
    machine: str
    symptomes: list[SYMPTOMES] = Field(min_length=1)
    urgence: int = Field(ge=1, le=3)
    temperature_c: float | None = Field(default=None, ge=-20, le=150)


class AvecLimite(SansLimite):
    symptomes: list[SYMPTOMES] = Field(min_length=1, max_length=3)


for nom, formulaire in [("min_length=1 seul", SansLimite), ("min_length=1, max_length=3", AvecLimite)]:
    schema = formulaire.model_json_schema()
    print(f"=== {nom} ===")
    print("Champ symptomes dans le schéma envoyé à Ollama :")
    print("  " + json.dumps(schema["properties"]["symptomes"], ensure_ascii=False))
    total = 0.0
    for message in messages():
        with Chrono() as c:
            brut = ollama(consigne(message), schema=schema)
        total += c.secondes
        try:
            incident = formulaire.model_validate_json(brut)
            etat = f"VALIDE  symptomes={incident.symptomes}"
        except ValidationError as e:
            etat = f"INVALIDE ({e.errors()[0]['type']})"
        print(f"  ({c.secondes:5.1f} s) {message}\n      -> {brut.strip()}\n      {etat}")
    print(f"--> temps total : {total:.1f} s\n")
