# Compte rendu · TP7 : intégration continue, surveillance et déploiement

**Groupe :** 5IIR G2  ·  **Membres :** Salma Chair, [à compléter]  ·  **Date :** 01/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP7.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `tp/TP7`)

Où se trouve votre fichier `ci.yml` dans le dépôt (chemin complet depuis la racine) ?

`.github/workflows/ci.yml`, à la racine du dépôt. Le projet est dans `tp/TP7` : dans `ci.yml`, `working-directory`, `cache-dependency-path` et les chemins de l'artefact pointent donc vers `tp/TP7`.

Dernière ligne de `python -m pytest` après la mise en place :

```
8 failed, 42 passed, 4 warnings in 7.63s
```

Les 8 échecs : 3 dans `tests/test_ci.py` (les TODO de `ci.yml`) et 5 dans `tests/test_monitoring.py` (les TODO du sprint 2).

## 2. Sprint 1 : le fichier ci.yml

Votre fichier `ci.yml` (les deux jobs) :

```yaml
name: ci

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

defaults:
  run:
    working-directory: tp/TP7          # le projet est dans ce dossier du dépôt

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: "3.11"
          cache: pip
          cache-dependency-path: tp/TP7/requirements.txt
      - run: pip install -r requirements.txt
      - run: pip install -e .
      - run: ruff check maintai tests ui
      - run: python -m maintai.dataset
      - run: python -m maintai.train
      - run: python -m pytest
      - uses: actions/upload-artifact@v6
        with:
          name: maintai-modele
          path: |
            tp/TP7/models/
            tp/TP7/data/sensors.csv

  image:
    needs: test                        # ne démarre que si le job test est vert
    runs-on: ubuntu-latest
    permissions:
      contents: read                   # lire le code
      packages: write                  # publier l'image sur ghcr.io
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
| lien du run (onglet Actions) | [à compléter] |
| durée | [à compléter] |
| étape en échec | `python -m pytest` (job `test`) |
| étapes et job « skipped » | l'étape `actions/upload-artifact` (après l'échec), et tout le job `image` (`needs: test`) |
| tests en échec (journal de l'étape rouge) | les 5 tests de `tests/test_monitoring.py` : `test_each_request_is_logged_with_its_status_and_duration`, `test_stats_count_requests_and_server_errors`, `test_each_prediction_is_written_to_the_log`, `test_hotter_machines_drift_on_temperature_only`, `test_drift_command_exit_code` |

**Piège.** Avec `ci.yml` resté dans `TP/TP7/.github/workflows/`, que montre l'onglet Actions ? Pourquoi ?

L'onglet Actions ne montre aucun workflow : il propose seulement d'en créer un (« Get started with GitHub Actions »), et aucun run ne se lance. GitHub ne lit les workflows que dans `.github/workflows/` **à la racine du dépôt**. Un dossier `.github` placé dans un sous-dossier est un dossier ordinaire.

Pourquoi ne faut-il pas fusionner une pull request rouge ?

Une PR rouge veut dire que le code ne passe pas le lint, l'entraînement, les tests ou la construction de l'image sur une machine neuve. La fusionner amène ce code cassé sur `main` : toute l'équipe en hérite, et le prochain tag `v*` publierait une image défectueuse. Le contrôle de la CI ne sert à rien si on l'ignore.

## 3. Sprint 2 : surveiller

Trois lignes de `docker compose logs api` :

```
api-1  | 2026-12-01 17:18:09,064 INFO POST /v1/predict 200 1.2 ms
api-1  | 2026-12-01 17:18:09,065 INFO POST /v1/predict 200 1.1 ms
api-1  | 2026-12-01 17:18:09,964 INFO GET /stats 200 0.7 ms
```

Réponse de `GET /stats` après vos essais :

```
{"requests":103,"errors":0,"mean_latency_ms":2.6,"by_status":{"200":103}}
```

| Relevés envoyés | Commande | Sortie de `python -m maintai.drift` (variable, écart) | Code de sortie |
|---|---|---|---|
| normaux | `simulate --key MaCle2026` | 50 relevés : temperature_c 0.02, vibration_mm_s 0.06, load_pct 0.02, runtime_hours 0.12 → « Pas de dérive. » | 0 |
| puis plus chauds | `simulate --key MaCle2026 --hotter 15 --seed 2` | 100 relevés : **temperature_c 0.76 DÉRIVE**, vibration_mm_s 0.03, load_pct 0.04, runtime_hours 0.13 → « Dérive sur : temperature_c » | 1 |

Le run de la pull request après le sprint 2 : lien, durée, résultat.

[à compléter : lien, durée] · résultat : vert, jobs `test` et `image` réussis, étape « Publier l'image » sautée (pas de tag).

## 4. Sprint 3 : publier et déployer

Le nom complet de l'image publiée (dernière ligne de l'étape « Publier l'image ») :

```
[à compléter, normalement : ghcr.io/hamza-ai-code/maintai:v0.5.0]
```

Sur le PC de déploiement (prénom du membre : [à compléter]), sortie de `docker compose ps` :

```
(collez ici)
```

| Essai, depuis un **autre** PC | Adresse utilisée | Réponse |
|---|---|---|
| `GET /health` | `http://<IP>:8000/health` | [à compléter] |
| l'interface Streamlit | `http://<IP>:8501` | [à compléter] |
| `simulate --url ... --hotter 15` | `http://<IP>:8000` | [à compléter] |

Sortie de `docker compose exec api python -m maintai.drift` sur le PC de déploiement :

```
(collez ici)
```

Pourquoi l'écart de `temperature_c` est-il plus grand ici qu'au sprint 2, pour des relevés aussi chauds ?

Sur le PC de déploiement, le journal `logs/predictions.jsonl` est neuf : il ne contient que les 50 relevés chauds, donc la moyenne est décalée d'environ 15 °C, soit à peu près 1,5 écart-type. Au sprint 2, ces relevés chauds étaient mélangés à 50 relevés normaux déjà présents dans le journal. La moyenne n'était alors décalée que d'environ 7,5 °C, d'où l'écart de 0,76.

Mise à jour puis retour arrière :

| Étape | Valeur de `MAINTAI_IMAGE` | Version affichée dans `/docs` | Durée |
|---|---|---|---|
| version 1 | `ghcr.io/hamza-ai-code/maintai:v0.5.0` | 0.5.0 | [à compléter] |
| version 2 | `ghcr.io/hamza-ai-code/maintai:v0.5.1` | 0.5.1 | [à compléter] |
| retour arrière | `ghcr.io/hamza-ai-code/maintai:v0.5.0` | 0.5.0 | [à compléter] |

Que faut-il sur le PC de déploiement ? Qu'est-ce qui n'y est **pas** ?

Il faut seulement Docker et un dossier avec `compose.yaml` (copié de `deploy/compose.yaml`), un `.env` (l'image à lancer et la clé API), et l'artefact de la CI : `models/` (le modèle) et `data/` (la référence pour la dérive). Il n'y a ni Python, ni code source, ni dépôt Git, ni bibliothèques : tout cela est dans l'image publiée sur ghcr.io.

## 5. Comparaison : MLflow + Docker + GitHub Actions, Kubeflow, Azure ML

| Critère | Notre chaîne (MLflow, DVC, Docker, Actions) | Kubeflow | Azure ML |
|---|---|---|---|
| Où ça tourne | Nos PC, les runners GitHub, n'importe quelle machine avec Docker | Un cluster Kubernetes (sur site ou dans le cloud) | Le cloud Microsoft Azure |
| Ce qu'il faut installer ou payer | Outils libres et gratuits ; GitHub Actions gratuit dans une limite de minutes | Un cluster Kubernetes à installer et administrer : coût d'infrastructure et de compétences | Abonnement Azure, paiement à l'usage (calcul, stockage, endpoints) |
| Suivi des expériences | MLflow (paramètres, métriques, modèles), DVC pour les données | Kubeflow Pipelines (artefacts, métadonnées) ; on y branche souvent MLflow | Intégré (jobs, métriques, registre de modèles, compatible MLflow) |
| Pipeline d'entraînement planifié | À construire nous-mêmes (Actions avec `schedule`, scripts) | Natif : pipelines en conteneurs, planifiables et reproductibles | Natif : pipelines Azure ML et planifications |
| Mise en service du modèle | Image Docker + `docker compose`, déploiement et retour arrière à la main | KServe sur Kubernetes : mise à l'échelle automatique, déploiements progressifs | Endpoints gérés (en ligne ou par lots) en quelques clics ou commandes |
| Surveillance | Faite main : journal, `/stats`, `maintai.drift` | Outils Kubernetes (Prometheus, Grafana) à ajouter | Intégrée : surveillance des endpoints et de la dérive des données |
| Quand ça vaut la complexité | Petit projet, petite équipe, un modèle, budget nul | Beaucoup de modèles et d'équipes, infrastructure Kubernetes déjà en place | Entreprise déjà sur Azure, qui veut un service géré et accepte de payer et de dépendre d'un fournisseur |

Pour MaintAI aujourd'hui, que recommandez-vous, et à partir de quand changeriez-vous d'avis ?

Nous recommandons de garder notre chaîne : un seul modèle, une petite équipe et une seule machine de déploiement. Elle couvre déjà le suivi, les tests, l'image et le retour arrière, sans coût. Nous changerions d'avis s'il fallait réentraîner régulièrement plusieurs modèles, servir beaucoup d'utilisateurs avec une forte disponibilité, ou si plusieurs équipes travaillaient dessus. Nous choisirions alors Azure ML si l'entreprise est déjà sur Azure, et Kubeflow si elle a déjà un cluster Kubernetes.

## 6. Décision : l'ADR 006

Dans `docs/adr/006-deploiement.md` : comment l'image et le modèle arrivent sur le PC de déploiement, et comment revenir en arrière. Résumez en deux phrases :

L'image est construite et publiée par la CI sur `ghcr.io` pour chaque tag `v*`, et le PC de déploiement la télécharge via `MAINTAI_IMAGE` dans `.env`. Le modèle et les données viennent de l'artefact `maintai-modele` du même run, montés en volumes en lecture seule. Pour revenir en arrière, on remet l'ancien tag dans `MAINTAI_IMAGE`, puis on lance `docker compose up -d`.

## 7. Questions de compréhension

1. Intégration continue : que vérifie-t-elle, et que ne vérifie-t-elle pas ?
   Elle vérifie, à chaque push et à chaque PR, sur une machine neuve, que le code s'installe, passe le lint (`ruff`), que l'entraînement tourne, que les tests passent et que l'image Docker se construit. Elle ne vérifie pas ce que les tests ne couvrent pas : la qualité du modèle sur des données réelles, le bon fonctionnement du déploiement, les performances en charge ou la dérive des données en production.
2. Pourquoi l'image n'est-elle publiée que pour un tag `v*`, et pas à chaque push ?
   Un tag est une décision de livrer une version précise. Publier à chaque push remplirait le registre d'images intermédiaires sans nom stable. Avec un tag, chaque image a un numéro de version fixe qu'on peut déployer, comparer et remettre en service lors d'un retour arrière.
3. Le mot de passe de ghcr.io n'apparaît nulle part dans `ci.yml`. D'où vient-il ?
   Il vient de `secrets.GITHUB_TOKEN`, un jeton que GitHub crée automatiquement pour chaque run et qui expire à la fin du run. Ses droits sont limités par le bloc `permissions` du job (`packages: write`). Il est masqué dans les journaux.
4. `/health` répond `ok` mais les prédictions sont fausses. Lequel des trois niveaux de surveillance peut le voir ?
   Seulement le troisième niveau, celui du modèle : le journal des prédictions et la détection de dérive. `/health` (le service) et `/stats` (les requêtes) ne voient que des réponses 200 rapides. La dérive signale que les entrées ne ressemblent plus aux données d'entraînement. Pour confirmer que les prédictions sont fausses, il faut en plus les comparer aux pannes réellement observées.

## 8. Le rendu Git

- Lien de la pull request : [à compléter]
- La CI est verte sur la pull request : [oui / non]
- Le tag `tp7` existe sur GitHub : [oui / non]
- `git status` avant le commit : `.env`, `models/`, `logs/` ou `data/*.csv` apparaissaient-ils ? non (ils sont ignorés par `.gitignore`)

## 9. Ce qui reste flou

[à compléter]
