# Compte rendu · TP7 : intégration continue, surveillance et déploiement

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 27/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP7.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `TP/TP7`)

Où se trouve votre fichier `ci.yml` dans le dépôt (chemin complet depuis la racine) ?

`.github/workflows/ci.yml` (à la racine du dépôt).

Dernière ligne de `python -m pytest` après la mise en place :

```
9 failed, 41 passed  (sous Linux ; 8 échecs attendus + le test du working-directory, qui attend tp/TP7/Hamza_Zaidi)
```

## 2. Sprint 1 : le fichier ci.yml

Votre fichier `ci.yml` (les deux jobs) :

```yaml
# Intégration continue de MaintAI (TP7).
# GitHub ne lit ce fichier qu'à la racine du dépôt : .github/workflows/ci.yml
# À chaque push sur main et à chaque pull request : lint, entraînement, tests, image Docker.
# À chaque tag v* (v0.5.0, v0.5.1...) : l'image est en plus publiée sur ghcr.io.

name: ci

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

defaults:
  run:
    working-directory: tp/TP7/Hamza_Zaidi          # le projet est dans ce dossier du dépôt

jobs:
  test:
    runs-on: ubuntu-latest             # une machine Linux neuve, prêtée par GitHub
    steps:
      - uses: actions/checkout@v5      # 1. récupérer le code du commit
      - uses: actions/setup-python@v6  # 2. installer Python, comme sur nos PC
        with:
          python-version: "3.11"
          cache: pip
          cache-dependency-path: tp/TP7/Hamza_Zaidi/requirements.txt
      - run: pip install -r requirements.txt
      - run: pip install -e .
      - run: ruff check maintai tests ui
      - run: python -m maintai.dataset
      - run: python -m maintai.train
      - run: python -m pytest
      - uses: actions/upload-artifact@v6       # 7. le modèle produit, téléchargeable depuis la page du run
        with:
          name: maintai-modele
          path: |
            tp/TP7/Hamza_Zaidi/models/
            tp/TP7/Hamza_Zaidi/data/sensors.csv

  image:
    needs: test
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v5
      - run: docker build -t maintai:ci .
      - name: Publier l'image (tags v* seulement)
        if: startsWith(github.ref, 'refs/tags/v')
        run: |
          IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/maintai:${GITHUB_REF_NAME}
          echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin
          docker tag maintai:ci "$IMAGE"
          docker push "$IMAGE"
          echo "Image publiée : $IMAGE"
```

Le premier run de la pull request :

| Question | Réponse |
|---|---|
| lien du run (onglet Actions) | |
| durée | |
| étape en échec | |
| étapes et job « skipped » | |
| tests en échec (journal de l'étape rouge) | les 5 tests de `tests/test_monitoring.py` (vu en local) |

**Piège.** Avec `ci.yml` resté dans `TP/TP7/.github/workflows/`, que montre l'onglet Actions ? Pourquoi ?

Aucun run. GitHub ne lit les workflows que dans `.github/workflows/` à la racine du dépôt.

Pourquoi ne faut-il pas fusionner une pull request rouge ?

Une étape a échoué : le code fusionné casserait `main`, et on pourrait publier une version non testée.

## 3. Sprint 2 : surveiller

Trois lignes de `docker compose logs api` :

```
2026-12-27 22:12:48,361 INFO POST /v1/predict 200 47.3 ms
2026-12-27 22:12:48,416 INFO POST /v1/predict 200 52.5 ms
2026-12-27 22:12:51,366 INFO GET /stats 200 2.0 ms
```

Réponse de `GET /stats` après vos essais :

```
{"requests": 101, "errors": 0, "mean_latency_ms": 57.3, "by_status": {"200": 101}}
```

| Relevés envoyés | Commande | Sortie de `python -m maintai.drift` (variable, écart) | Code de sortie |
|---|---|---|---|
| normaux | `simulate --key ...` | temperature_c 0.02 ok, vibration_mm_s 0.06 ok, load_pct 0.02 ok, runtime_hours 0.12 ok | 0 |
| puis plus chauds | `simulate --key ... --hotter 15 --seed 2` | temperature_c 0.76 DÉRIVE, vibration_mm_s 0.03 ok, load_pct 0.04 ok, runtime_hours 0.13 ok | 1 |

Le run de la pull request après le sprint 2 : lien, durée, résultat.

…

## 4. Sprint 3 : publier et déployer

Le nom complet de l'image publiée (dernière ligne de l'étape « Publier l'image ») :

```
ghcr.io/…/maintai:…
```

Sur le PC de déploiement (prénom du membre : …), sortie de `docker compose ps` :

```
(collez ici)
```

| Essai, depuis un **autre** PC | Adresse utilisée | Réponse |
|---|---|---|
| `GET /health` | `http://<IP>:8000/health` | |
| l'interface Streamlit | `http://<IP>:8501` | |
| `simulate --url ... --hotter 15` | | |

Sortie de `docker compose exec api python -m maintai.drift` sur le PC de déploiement :

```
(collez ici)
```

Pourquoi l'écart de `temperature_c` est-il plus grand ici qu'au sprint 2, pour des relevés aussi chauds ?

Au sprint 2, le journal mélangeait 50 relevés normaux et 50 chauds : la moyenne était diluée. Sur le PC de déploiement, le journal est neuf et ne contient que des relevés chauds.

Mise à jour puis retour arrière :

| Étape | Valeur de `MAINTAI_IMAGE` | Version affichée dans `/docs` | Durée |
|---|---|---|---|
| version 1 | | | |
| version 2 | | | |
| retour arrière | | | |

Que faut-il sur le PC de déploiement ? Qu'est-ce qui n'y est **pas** ?

Il faut Docker, `compose.yaml`, un `.env` écrit à la main, `models/` et `data/` (artefact du run). Il n'y a ni Python, ni le code source, ni Git.

## 5. Comparaison : MLflow + Docker + GitHub Actions, Kubeflow, Azure ML

Une page au plus. Complétez le tableau avec la démonstration et vos lectures.

| Critère | Notre chaîne (MLflow, DVC, Docker, Actions) | Kubeflow | Azure ML |
|---|---|---|---|
| Où ça tourne | Mon PC et les machines de GitHub | Un cluster Kubernetes | Le cloud Azure |
| Ce qu'il faut installer ou payer | Python, Docker, compte GitHub ; gratuit ici | Kubernetes et Kubeflow ; on paie le cluster et son entretien | Un abonnement Azure ; calcul payé à l'usage |
| Suivi des expériences | MLflow (DVC pour les données) | Métadonnées et runs des pipelines | Intégré, compatible MLflow |
| Pipeline d'entraînement planifié | Pas en place (possible avec `schedule` dans Actions) | Oui, Kubeflow Pipelines | Oui, pipelines et planifications |
| Mise en service du modèle | Image Docker sur ghcr.io et `docker compose` | KServe sur le cluster | Endpoints gérés |
| Surveillance | Journal, `/stats`, `maintai.drift` | À assembler (Prometheus, Grafana, outils de dérive) | Azure Monitor et suivi de la dérive |
| Quand ça vaut la complexité | Une petite équipe, un modèle, un PC | Beaucoup de modèles, GPU, plusieurs équipes | Entreprise déjà sur Azure, sans équipe serveurs |

Pour MaintAI aujourd'hui, que recommandez-vous, et à partir de quand changeriez-vous d'avis ?

Garder notre chaîne : un seul modèle, peu de données, un PC. Je changerais avec plusieurs modèles, un réentraînement régulier ou de gros volumes : Azure ML si l'entreprise est sur Azure, Kubeflow si elle gère déjà un cluster Kubernetes.

## 6. Décision : l'ADR 006

Dans `docs/adr/006-deploiement.md` : comment l'image et le modèle arrivent sur le PC de déploiement, et comment revenir en arrière. Résumez en deux phrases :

L'image est publiée par la CI sur ghcr.io pour chaque tag `v*`, et le modèle du même run est téléchargé comme artefact. Pour revenir en arrière, on remet l'ancien tag dans `MAINTAI_IMAGE` puis `docker compose up -d`.

## 7. Questions de compréhension

1. Intégration continue : que vérifie-t-elle, et que ne vérifie-t-elle pas ?
   Elle vérifie sur une machine neuve l'installation, le style, l'entraînement, les tests et la construction de l'image. Elle ne vérifie pas la qualité du modèle sur les données réelles, ni le déploiement, ni la dérive.
2. Pourquoi l'image n'est-elle publiée que pour un tag `v*`, et pas à chaque push ?
   Un tag désigne une version choisie, que l'on peut nommer, déployer et retrouver pour revenir en arrière.
3. Le mot de passe de ghcr.io n'apparaît nulle part dans `ci.yml`. D'où vient-il ?
   GitHub crée un `GITHUB_TOKEN` temporaire pour chaque run (`secrets.GITHUB_TOKEN`).
4. `/health` répond `ok` mais les prédictions sont fausses. Lequel des trois niveaux de surveillance peut le voir ?
   Le niveau 3, le modèle : il voit que les données reçues ont changé. La dérive ne prouve pas que les prédictions sont fausses, et pour le savoir il faut les pannes réelles.

## 8. Le rendu Git

- Lien de la pull request : …
- La CI est verte sur la pull request : oui / non
- Le tag `tp7` existe sur GitHub : oui / non
- `git status` avant le commit : `.env`, `models/`, `logs/` ou `data/*.csv` apparaissaient-ils ? oui / non

## 9. Ce qui reste flou

…
