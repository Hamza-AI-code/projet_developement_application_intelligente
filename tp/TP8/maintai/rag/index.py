"""L'index des documents : découper, calculer les vecteurs une fois, chercher par le sens.

Usage : python -m maintai.rag.index                       (construit l'index de corpus/)
        python -m maintai.rag.index --taille 150 --chevauchement 30
        python -m maintai.rag.index --question "Que faire si la vibration dépasse 15 mm/s ?"
"""
import argparse
import json
import re
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import httpx
import numpy as np

from maintai.config import get_settings

# Un modèle d'embedding, pour le reste du code : des textes en entrée, une matrice en sortie
Embedder = Callable[[list[str]], np.ndarray]


def ollama_embed(textes: list[str]) -> np.ndarray:
    """Un vecteur par texte, calculé par le serveur Ollama (une ligne par texte)."""
    s = get_settings()
    r = httpx.post(f"{s.llm_url}/api/embed", json={"model": s.embed_model, "input": textes}, timeout=600)
    r.raise_for_status()
    return np.array(r.json()["embeddings"], dtype=np.float32)


def normaliser(vecteurs: np.ndarray) -> np.ndarray:
    """Ramène chaque ligne à la longueur 1 : le cosinus devient un simple produit scalaire."""
    return vecteurs / np.linalg.norm(vecteurs, axis=1, keepdims=True)


def decouper(texte: str, taille: int = 60, chevauchement: int = 15) -> list[str]:
    """Des morceaux de `taille` mots ; deux morceaux voisins partagent `chevauchement` mots."""
    if not 0 <= chevauchement < taille:
        raise ValueError("Il faut 0 <= chevauchement < taille")
    mots = texte.split()
    if len(mots) <= taille:                     # texte court : un seul morceau
        return [" ".join(mots)]
    pas = taille - chevauchement                # 60 - 15 : on avance de 45 mots
    morceaux = []
    for debut in range(0, len(mots), pas):
        morceaux.append(" ".join(mots[debut:debut + taille]))
        if debut + taille >= len(mots):         # ce morceau atteint la fin : aucun mot perdu, on s'arrête
            break
    return morceaux


@dataclass
class Index:
    morceaux: list[dict]          # {"source": "procedure_vibration.md", "texte": "..."}
    vecteurs: np.ndarray          # une ligne de longueur 1 par morceau

    def enregistrer(self, dossier: Path) -> None:
        dossier.mkdir(parents=True, exist_ok=True)
        np.save(dossier / "vecteurs.npy", self.vecteurs)
        with (dossier / "morceaux.jsonl").open("w", encoding="utf-8") as f:
            for m in self.morceaux:
                f.write(json.dumps(m, ensure_ascii=False) + "\n")

    @classmethod
    def charger(cls, dossier: Path) -> "Index":
        if not (dossier / "vecteurs.npy").exists():
            raise FileNotFoundError(f"Pas d'index dans {dossier} : lancez python -m maintai.rag.index")
        with (dossier / "morceaux.jsonl").open(encoding="utf-8") as f:
            morceaux = [json.loads(line) for line in f]
        return cls(morceaux, np.load(dossier / "vecteurs.npy"))


def titre_du_document(texte: str) -> str:
    """La première ligne non vide du document, sans les # du titre Markdown."""
    for ligne in texte.splitlines():
        if ligne.strip():
            return ligne.strip().lstrip("#").strip()
    return ""


def construire_index(dossier: Path, embed: Embedder, taille: int = 60, chevauchement: int = 15,
                     avec_titre: bool = False) -> Index:
    """Découpe chaque document .md du dossier, et calcule le vecteur de chaque morceau.

    avec_titre (exercice 5) : le titre du document est mis au début de chaque morceau,
    pour qu'un morceau du milieu (« 4 000 heures : vidange ») sache de quelle machine il parle.
    """
    morceaux = []
    for chemin in sorted(dossier.glob("*.md")):
        texte = chemin.read_text(encoding="utf-8")
        titre = titre_du_document(texte)
        for morceau in decouper(texte, taille, chevauchement):
            if avec_titre and not morceau.lstrip("# ").startswith(titre):
                morceau = f"{titre}. {morceau}"
            morceaux.append({"source": chemin.name, "texte": morceau})
    if not morceaux:
        raise FileNotFoundError(f"Aucun document .md dans {dossier}")
    return Index(morceaux, normaliser(embed([m["texte"] for m in morceaux])))


def chercher(question: str, index: Index, embed: Embedder, k: int = 3) -> list[dict]:
    """Les k morceaux les plus proches de la question, du plus proche au moins proche."""
    q = normaliser(embed([question]))[0]                 # 1. vecteur de la question, longueur 1
    scores = index.vecteurs @ q                          # 2. un cosinus par morceau, en une opération
    meilleurs = np.argsort(scores)[::-1][:k]             # 3. les k plus grands, du plus grand au plus petit
    return [                                             # 4. source, texte et score arrondi
        {
            "source": index.morceaux[i]["source"],
            "texte": index.morceaux[i]["texte"],
            "score": round(float(scores[i]), 3),
        }
        for i in meilleurs
    ]


MOTS = re.compile(r"\w+")


def mots_significatifs(texte: str) -> set[str]:
    """Les mots de plus de 3 lettres, en minuscules, sans la ponctuation."""
    return {m for m in MOTS.findall(texte.lower()) if len(m) > 3}


def chercher_mots(question: str, morceaux: list[dict], k: int = 3) -> list[dict]:
    """Exercice 6 : les k morceaux qui partagent le plus de mots (> 3 lettres) avec la question.

    Aucun embedding : on compte les mots communs. À égalité, l'ordre du corpus départage.
    """
    q = mots_significatifs(question)
    scores = [len(q & mots_significatifs(m["texte"])) for m in morceaux]
    meilleurs = sorted(range(len(morceaux)), key=lambda i: -scores[i])[:k]
    return [{"source": morceaux[i]["source"], "texte": morceaux[i]["texte"], "score": scores[i]}
            for i in meilleurs]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m maintai.rag.index")
    p.add_argument("--taille", type=int, default=60, help="mots par morceau")
    p.add_argument("--chevauchement", type=int, default=15, help="mots partagés par deux morceaux voisins")
    p.add_argument("--question", help="chercher dans l'index existant au lieu de le construire")
    p.add_argument("-k", type=int, default=3)
    p.add_argument("--titre", action="store_true", help="mettre le titre du document dans chaque morceau")
    args = p.parse_args(sys.argv[1:] if argv is None else argv)
    s = get_settings()
    if args.question:
        for r in chercher(args.question, Index.charger(s.index_dir), ollama_embed, args.k):
            print(f"{r['score']:.3f}  {r['source']:<32} {r['texte'][:70]}...")
        return 0
    debut = time.perf_counter()
    index = construire_index(s.corpus_dir, ollama_embed, args.taille, args.chevauchement, args.titre)
    index.enregistrer(s.index_dir)
    print(f"{len(index.morceaux)} morceaux de {args.taille} mots (chevauchement {args.chevauchement}), "
          f"vecteurs de {index.vecteurs.shape[1]} nombres, {time.perf_counter() - debut:.0f} s -> {s.index_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())