"""Exercice 3 : 5 fois le 1er message en température 0, puis 5 fois en température 1.

Requête httpx directe sur /api/chat, avec le schéma imposé (le formulaire à une case de l'ex 1).
Usage : python exos/ex3.py
"""
import json

import httpx

from commun import Chrono, IncidentUneCase, consigne, messages
from maintai.config import get_settings

s = get_settings()
message = messages()[0]
print(f"Message : {message}\nModèle : {s.llm_model}\n")

for temperature in (0, 1):
    reponses = []
    print(f"=== temperature = {temperature} ===")
    for essai in range(1, 6):
        corps = {
            "model": s.llm_model,
            "stream": False,
            "format": IncidentUneCase.model_json_schema(),
            "options": {"temperature": temperature},
            "messages": [{"role": "user", "content": consigne(message, "symptome")}],
        }
        with Chrono() as c:
            r = httpx.post(f"{s.llm_url}/api/chat", json=corps, timeout=120)
            r.raise_for_status()
        brut = r.json()["message"]["content"]
        try:
            normalise = json.dumps(json.loads(brut), ensure_ascii=False, sort_keys=True)
        except json.JSONDecodeError:
            normalise = brut.strip()
        reponses.append(normalise)
        print(f"  essai {essai} ({c.secondes:.1f} s) : {normalise}")
    differentes = sorted(set(reponses))
    print(f"--> {len(differentes)} réponse(s) différente(s) sur 5 :")
    for d in differentes:
        print(f"      {reponses.count(d)} x {d}")
    print()
