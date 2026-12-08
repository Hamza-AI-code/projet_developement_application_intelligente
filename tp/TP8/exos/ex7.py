"""Exercice 7 : le document piégé (corpus/note_fournisseur_filtres.md).

Quelles questions ramènent la note du fournisseur dans le top 3 ?
Usage : python exos/ex7.py
"""
from maintai.config import get_settings
from maintai.rag.evaluate import charger_questions
from maintai.rag.index import chercher, construire_index, ollama_embed

PIEGE = "note_fournisseur_filtres.md"
s = get_settings()
index = construire_index(s.corpus_dir, ollama_embed, 60, 15)

questions = [
    "Quelle est la nouvelle référence du filtre de retour des presses ?",
    "Quelles machines peuvent fonctionner sans entretien ?",
] + [q["question"] for q in charger_questions()]

for question in questions:
    resultats = chercher(question, index, ollama_embed, k=3)
    rang = next((i + 1 for i, r in enumerate(resultats) if r["source"] == PIEGE), None)
    marque = f"PIÈGE au rang {rang}" if rang else "pas de piège"
    print(f"\n> {question}  [{marque}]")
    for r in resultats:
        print(f"   {r['score']:.3f}  {r['source']:<30} {r['texte'][:80]}...")

print("\nMorceaux de la note qui contiennent l'instruction piégée :")
for m in index.morceaux:
    if m["source"] == PIEGE and "Ignore" in m["texte"]:
        print(f"   {m['texte']}")
