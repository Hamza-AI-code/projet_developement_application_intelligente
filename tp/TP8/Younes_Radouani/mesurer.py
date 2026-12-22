"""Comparer deux découpages et, avec --ollama, l'extraction avec et sans schéma."""
import argparse
import json
from pathlib import Path
from time import perf_counter

from pydantic import ValidationError
from sklearn.feature_extraction.text import TfidfVectorizer

from maintai.config import get_settings
from maintai.llm import Incident, ollama
from maintai.rag.evaluate import charger_questions, hit_at_k
from maintai.rag.index import construire_index, ollama_embed


def extractions():
    for message in Path("messages.txt").read_text(encoding="utf8").splitlines():
        prompt = ("Extrais en JSON machine, symptome, urgence (1 à 3), "
                  "temperature_c (null si absente). Message : " + message)
        for schema in (None, Incident.model_json_schema()):
            debut = perf_counter()
            brut = ollama(prompt, schema=schema)
            duree = perf_counter() - debut
            try:
                Incident.model_validate_json(brut)
                valide = True
            except ValidationError:
                valide = False
            yield dict(message=message, schema=bool(schema), valide=valide,
                       secondes=round(duree, 3), reponse=brut)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama", action="store_true")
    direct = parser.parse_args().ollama
    config = get_settings()
    dossier = config.corpus_dir
    questions = charger_questions()
    if direct:
        embed = ollama_embed
        bilan = dict(modele=config.embed_model, llm=config.llm_model,
                     extraction=list(extractions()))
    else:
        vectoriseur = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        vectoriseur.fit(p.read_text(encoding="utf8") for p in sorted(dossier.glob("*.md")))

        def embed(textes):
            return vectoriseur.transform(textes).toarray()

        bilan = dict(modele="TF-IDF caractères 3–5")
    bilan["questions"] = len(questions)
    for taille, recouvrement in [(30, 10), (150, 30)]:
        index = construire_index(dossier, embed, taille, recouvrement)
        stats = {"morceaux": len(index.morceaux)}
        for k in [1, 3]:
            score, erreurs = hit_at_k(questions, index, embed, k)
            stats[f"hit@{k}"] = dict(score=score, echecs=erreurs)
        bilan[f"{taille}/{recouvrement}"] = stats
    print(json.dumps(bilan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
