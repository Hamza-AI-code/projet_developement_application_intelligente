"""Exercice 6 : les mots (chercher_mots, sans embedding) contre le sens (chercher, avec embeddings).

Pour 30, 60 et 150 mots : hit@1 et hit@3 des deux méthodes sur les 15 questions.
Usage : python exos/ex6.py
"""
from commun import Chrono
from maintai.config import get_settings
from maintai.rag.evaluate import charger_questions, est_trouve
from maintai.rag.index import chercher, chercher_mots, construire_index, ollama_embed

s = get_settings()
questions = charger_questions()
lignes = []

for taille in (30, 60, 150):
    chevauchement = taille // 4
    with Chrono() as c_index:
        index = construire_index(s.corpus_dir, ollama_embed, taille, chevauchement)
    trouve = {}
    with Chrono() as c_mots:
        for k in (1, 3):
            trouve[("mots", k)] = [est_trouve(q, chercher_mots(q["question"], index.morceaux, k)) for q in questions]
    with Chrono() as c_sens:
        for k in (1, 3):
            trouve[("sens", k)] = [est_trouve(q, chercher(q["question"], index, ollama_embed, k)) for q in questions]
    n = len(questions)
    score = {cle: sum(v) / n for cle, v in trouve.items()}
    lignes.append((taille, len(index.morceaux), score))
    print(f"=== {taille} mots ({chevauchement}) : {len(index.morceaux)} morceaux, index {c_index.secondes:.0f} s ===")
    print(f"mots : hit@1 = {score[('mots', 1)]:.2f} · hit@3 = {score[('mots', 3)]:.2f}  ({c_mots.secondes:.2f} s)")
    print(f"sens : hit@1 = {score[('sens', 1)]:.2f} · hit@3 = {score[('sens', 3)]:.2f}  ({c_sens.secondes:.1f} s)")
    for i, q in enumerate(questions):
        if trouve[("sens", 3)][i] and not trouve[("mots", 3)][i]:
            print(f"  seul le SENS trouve @3 : {q['question']}")
        if trouve[("mots", 3)][i] and not trouve[("sens", 3)][i]:
            print(f"  seuls les MOTS trouvent @3 : {q['question']}")
    print()

print("| Taille | Morceaux | mots hit@1 | mots hit@3 | sens hit@1 | sens hit@3 |")
print("|---|---|---|---|---|---|")
for taille, n, sc in lignes:
    print(f"| {taille} | {n} | {sc[('mots', 1)]:.2f} | {sc[('mots', 3)]:.2f} | {sc[('sens', 1)]:.2f} | {sc[('sens', 3)]:.2f} |")
