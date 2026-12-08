"""Exercice 2 : 5 messages, sans schéma imposé ; avant / après nettoyer."""
from pathlib import Path

from pydantic import ValidationError

from maintai.llm import Incident, nettoyer, ollama

messages = [l for l in Path("messages.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
valides_brut = valides_nettoye = 0

for message in messages:
    consigne = (
        "Extrais l'incident de ce message de technicien. Réponds uniquement en JSON "
        f"avec les champs machine, symptome, urgence (1 à 3), temperature_c.\n\n{message}"
    )
    brut = ollama(consigne)                         # pas de schema= : le modèle écrit ce qu'il veut
    print(f"\n> {message}\n--- brut ---\n{brut}")
    for nom, texte in [("brut", brut), ("nettoyé", nettoyer(brut))]:
        try:
            Incident.model_validate_json(texte)
            print(f"[{nom}] VALIDE")
            if nom == "brut":
                valides_brut += 1
            else:
                valides_nettoye += 1
        except ValidationError as e:
            print(f"[{nom}] INVALIDE : {e.errors()[0]['type']} sur {e.errors()[0]['loc']}")

print(f"\nValides sans nettoyage : {valides_brut}/{len(messages)} · avec nettoyage : {valides_nettoye}/{len(messages)}")
