"""Un modèle de langage derrière une simple fonction : du message d'un technicien à un incident vérifié.

Usage : python -m maintai.llm "la presse 3 chauffe, 85 °C, et vibre fort depuis ce matin"
"""
import json
import sys
from collections.abc import Callable
from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError

from maintai.config import get_settings

# Un LLM, pour le reste du code : une fonction qui reçoit un texte et rend un texte
LLM = Callable[[str], str]


class Incident(BaseModel):
    """Le formulaire que le LLM doit remplir."""

    machine: str
    # Exercice 4 : une liste au lieu d'une seule case (« chauffe ET vibre »), de 1 à 3 symptômes
    symptomes: list[Literal["surchauffe", "vibration", "bruit", "fuite", "arret", "autre"]] = Field(
        min_length=1, max_length=3
    )
    urgence: int = Field(ge=1, le=3)
    temperature_c: float | None = Field(default=None, ge=-20, le=150)


def ollama(consigne: str, schema: dict | None = None) -> str:
    """Envoie la consigne au serveur Ollama et rend le texte de sa réponse."""
    s = get_settings()
    corps = {
        "model": s.llm_model,
        "stream": False,                        # la réponse entière, d'un coup
        "options": {"temperature": 0},          # extraction : la même réponse au même message
        "messages": [{"role": "user", "content": consigne}],
    }
    if schema is not None:
        corps["format"] = schema                # le modèle ne peut écrire que ce qui respecte le schéma
    r = httpx.post(f"{s.llm_url}/api/chat", json=corps, timeout=120)
    r.raise_for_status()
    return r.json()["message"]["content"]


def ollama_incident(consigne: str) -> str:
    """L'appel réel utilisé en service : Ollama, avec le formulaire Incident imposé."""
    return ollama(consigne, schema=Incident.model_json_schema())


def nettoyer(brut: str) -> str:
    """Retire l'encadré ```json ... ``` que certains modèles ajoutent autour du JSON."""
    texte = brut.strip()
    if texte.startswith("```"):
        texte = texte.split("\n", 1)[1] if "\n" in texte else ""   # enlève la ligne ```json
        texte = texte.rsplit("```", 1)[0]                          # enlève le ``` final
    return texte.strip()


def extraire_incident(message: str, llm: LLM) -> Incident:
    """Demande au LLM de remplir le formulaire ; vérifie ; renvoie l'erreur une fois ; abandonne."""
    consigne = (
        "Extrais l'incident de ce message de technicien. Réponds uniquement en JSON "
        f"avec les champs machine, symptomes (liste), urgence (1 à 3), temperature_c.\n\n{message}"
    )
    for _ in range(2):                          # au plus deux essais
        brut = llm(consigne)
        try:
            return Incident.model_validate_json(brut)   # lit ET vérifie le JSON
        except ValidationError as erreur:
            consigne += (
                f"\n\nRéponse invalide :\n{brut}\n"
                f"Erreurs : {erreur}\nCorrige et réponds uniquement en JSON valide."
            )
    raise ValueError("Le LLM n'a pas produit de JSON valide")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print('Usage : python -m maintai.llm "message du technicien"')
        return 2
    incident = extraire_incident(" ".join(argv), ollama_incident)
    print(json.dumps(incident.model_dump(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())