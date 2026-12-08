"""Exercice 8 : le serveur de la classe. Temps des 5 extractions, sur le serveur configuré.

Le serveur vient de MAINTAI_LLM_URL (par défaut http://localhost:11434).
Usage : python exos/ex8.py                  (un élève)
        python exos/ex8.py --parallele 3    (simule 3 élèves en même temps depuis ce PC)
"""
import argparse
import time
from concurrent.futures import ThreadPoolExecutor

from commun import messages
from maintai.config import get_settings
from maintai.llm import extraire_incident, ollama_incident


def une_passe(eleve: int) -> float:
    debut = time.perf_counter()
    for message in messages():
        t = time.perf_counter()
        incident = extraire_incident(message, ollama_incident)
        print(f"  élève {eleve} · {time.perf_counter() - t:5.1f} s · {incident.model_dump()}")
    return time.perf_counter() - debut


p = argparse.ArgumentParser()
p.add_argument("--parallele", type=int, default=1)
args = p.parse_args()
print(f"Serveur : {get_settings().llm_url} · {args.parallele} élève(s) en même temps\n")
debut = time.perf_counter()
with ThreadPoolExecutor(args.parallele) as pool:
    durees = list(pool.map(une_passe, range(1, args.parallele + 1)))
print(f"\nDurée par élève : {', '.join(f'{d:.1f} s' for d in durees)} · total {time.perf_counter() - debut:.1f} s")
