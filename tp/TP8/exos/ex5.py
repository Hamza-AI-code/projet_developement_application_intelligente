"""Exercice 5 : le titre du document dans chaque morceau, pour 30 et 60 mots.

Construit 4 index en mémoire (sans toucher à index/) : 2 tailles x (sans titre, avec titre).
Usage : python exos/ex5.py
"""
from commun import Chrono
from maintai.config import get_settings
from maintai.rag.evaluate import charger_questions, hit_at_k
from maintai.rag.index import construire_index, ollama_embed

s = get_settings()
questions = charger_questions()
lignes = []

for taille in (30, 60):
    chevauchement = taille // 4
    for avec_titre in (False, True):
        with Chrono() as c:
            index = construire_index(s.corpus_dir, ollama_embed, taille, chevauchement, avec_titre)
        h1, ratees1 = hit_at_k(questions, index, ollama_embed, k=1)
        h3, ratees3 = hit_at_k(questions, index, ollama_embed, k=3)
        nom = f"{taille} mots ({chevauchement}), {'avec' if avec_titre else 'sans'} titre"
        lignes.append((nom, len(index.morceaux), c.secondes, h1, h3))
        print(f"=== {nom} : {len(index.morceaux)} morceaux, index en {c.secondes:.0f} s ===")
        print(f"hit@1 = {h1:.2f} · hit@3 = {h3:.2f}")
        for q in ratees3:
            print(f"  ratée @3 : {q}")
        vidange = [m["texte"] for m in index.morceaux if "4 000 heures" in m["texte"]]
        for m in vidange:
            print(f"  morceau « 4 000 heures » : {m[:110]}...")
        print()

print("| Configuration | Morceaux | Index (s) | hit@1 | hit@3 |")
print("|---|---|---|---|---|")
for nom, n, sec, h1, h3 in lignes:
    print(f"| {nom} | {n} | {sec:.0f} | {h1:.2f} | {h3:.2f} |")
