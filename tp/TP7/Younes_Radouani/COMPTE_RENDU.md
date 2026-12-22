# TP7 · Intégrer, surveiller et déployer MaintAI

**Younes Radouani · EMSI Casablanca · 5IA G2 · 1er décembre 2026**

## 1. Mise en place et entraînement

Le TP part du projet MaintAI de la séance 9. Chaque relevé contient la température, la vibration, la charge et les heures de fonctionnement. L’API renvoie une probabilité de panne et déclenche une alerte à partir de 0,30. Le fichier de workflow est à la racine, dans `.github/workflows/ci.yml`. Les commandes applicatives s’exécutent dans `TP/TP7`.

**Environnement mesuré.** Python 3.12.14, scikit-learn 1.8.0, pytest 9.1.1. L’image et la CI du cours ciblent Python 3.11. Le modèle est une régression logistique précédée d’une standardisation. Sur 5 000 lignes synthétiques générées avec la graine 42, la séparation stratifiée réserve 4 000 lignes à l’apprentissage et 1 000 au test.

| Mesure sur le test | Modèle | Prédire systématiquement « pas de panne » |
|---|---:|---:|
| Exactitude | 90,4 % | 86,4 % |
| Rappel des pannes | 75,0 % | 0,0 % |
| Précision des alertes | 62,2 % | — |

Le rappel indique que trois pannes étiquetées sur quatre sont repérées dans cet échantillon. La précision indique qu’environ 62 alertes sur 100 correspondent à une panne du jeu de test. Run MLflow local `fc39cf5f59224c1e8fb7bc44919a8594`.

## 2. Sprint 1 · Intégration continue

Le job `test` installe les dépendances et le paquet, lance Ruff, génère les données, entraîne le modèle, exécute pytest et conserve l’artefact. Le job `image` dépend de `test`. Il construit l’image puis, dans la version des exercices, télécharge le modèle et vérifie le service. La publication est conditionnée par un tag `v*`.

| État du code | Résultat local pytest |
|---|---|
| Starter | 8 failed, 42 passed, 4 warnings in 10.41s |
| Sprint 1 | 5 failed, 45 passed, 4 warnings in 10.46s |
| Sprint 2 | 50 passed, 4 warnings in 10.60s |
| Exercices | 52 passed, 4 warnings in 12.20s |

Le sprint 1 échoue à l’étape pytest. Les cinq échecs concernent le journal HTTP, les compteurs de requêtes, le journal des prédictions, la dérive des machines chaudes et le code de sortie de la commande. La CI doit alors ignorer l’upload du modèle et le job image. Un workflow dans `TP/TP7/.github` reste invisible à GitHub. Fusionner à ce stade introduirait une régression connue sur main.

**Trace distante.** Aucun run GitHub n’a été lancé. Les durées indiquées sont celles de pytest sur le poste de travail. Les noms exacts des tests en échec figurent dans `resultats/tests.txt`.

### Workflow livré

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
    working-directory: TP/TP7          # le projet est dans ce dossier du dépôt

jobs:
  test:
    runs-on: ubuntu-latest             # une machine Linux neuve, prêtée par GitHub
    steps:
      - uses: actions/checkout@v5      # 1. récupérer le code du commit
      - uses: actions/setup-python@v6  # 2. installer Python, comme sur nos PC
        with:
          python-version: "3.11"
          cache: pip
          cache-dependency-path: TP/TP7/requirements.txt
      - run: pip install -r requirements.txt   # 3. les bibliothèques, versions figées
      - run: pip install -e .
      - run: ruff check maintai tests ui       # 4. le style et les erreurs simples
      - run: python -m maintai.dataset         # 5. les données et le modèle
      - run: python -m maintai.train
      - run: python -m pytest                  # 6. les tests : un seul échec et la CI est rouge
      - uses: actions/upload-artifact@v6       # 7. le modèle produit, téléchargeable depuis la page du run
        with:
          name: maintai-modele
          path: |
            TP/TP7/models/
            TP/TP7/data/sensors.csv

  image:
    needs: test                        # seulement si les tests sont verts
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write                  # le droit de publier sur ghcr.io
    steps:
      - uses: actions/checkout@v5
      - run: docker build -t maintai:ci .
      - uses: actions/download-artifact@v8
        with:
          name: maintai-modele
          path: TP/TP7
      - name: Vérifier le modèle et une prédiction dans l’image
        run: bash scripts/smoke.sh
      - name: Publier l'image (tags v* seulement)
        if: startsWith(github.ref, 'refs/tags/v')
        run: |
          IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/maintai:${GITHUB_REF_NAME}
          echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin
          docker tag maintai:ci "$IMAGE"
          docker push "$IMAGE"
          echo "Image publiée : $IMAGE"
```


## 3. Sprint 2 · Journal et dérive

Le middleware mesure chaque requête avec une horloge monotone, compte son code HTTP et journalise sa durée. Une prédiction réussie écrit une ligne JSON avec le relevé, l’heure UTC, la probabilité et l’alerte. Les compteurs sont en mémoire et propres au processus. Extrait du serveur Uvicorn local :

```text
2026-12-01 15:46:08,881 INFO GET /health 200 1.3 ms
2026-12-01 15:46:08,897 INFO POST /v1/predict 200 5.3 ms
2026-12-01 15:46:08,898 INFO POST /v1/predict 401 0.5 ms
```

| Envoi HTTP | Alertes du modèle | Écart de température du journal cumulé | Code drift |
|---|---:|---:|---:|
| 50 normaux, graine 1 | 10/50 | 0,02 | 0 |
| Puis 50 à +15 °C, graine 2 | 19/50 | 0,76 | 1 |
| 50 chauds seuls après remise à zéro | 19/50 | 1,54 | 1 |

La dérive correspond à la différence absolue des moyennes divisée par l’écart-type de la référence. Le seuil est strictement supérieur à 0,5 et il faut au moins 30 relevés. Les 50 températures normales diluent le changement dans le journal cumulé. Une alerte du modèle concerne une machine, une alarme de dérive concerne la distribution du lot.

**Sortie de /stats après la série et les sondes HTTP**
```text
{"requests": 106, "errors": 0, "mean_latency_ms": 1.9, "max_latency_ms": 6.2, "by_status": {"200": 105, "401": 1}}
```

La réponse 401 vient de la vérification sans clé. Le compteur errors recense les réponses 5xx.

## 4. Sprint 3 · Déploiement et retour arrière

Les vérifications HTTP ont utilisé des processus Uvicorn locaux avec le modèle entraîné. La production de démonstration est restée active pendant la recette du candidat. Les versions viennent de `/openapi.json`, qui alimente `/docs`.

| Version exécutée | /health | Version OpenAPI | Démarrage jusqu’à la première réponse saine |
|---|---|---|---:|
| v0.5.0 | ok, modèle chargé | 0.5.0 | 1,07 s |
| v0.5.1 | ok, modèle chargé | 0.5.1 | 1,16 s |
| v0.5.2 | ok, modèle chargé, version 0.5.2 | 0.5.2 | 0,95 s |
| Retour v0.5.0 sur le port du candidat | ok, modèle chargé | 0.5.0 | 1,00 s |

La sonde Streamlit locale a répondu `200 ok` sur `/_stcore/health`. Sur un poste Docker, le déploiement utilise `deploy/compose.yaml`, un `.env` local, l’image du tag et le modèle du même run. Seul Docker avec Compose est nécessaire sur le poste cible. Après une mise à jour, contrôler `docker compose ps`, `/health`, `/docs` et une prédiction depuis le réseau cible. Pour restaurer une version, rétablir également son modèle.

**Vérifications externes en attente.** Le dépôt de rendu et le registre n’ont reçu aucune publication. Il n’y a donc ni lien de PR, ni image publique vérifiée, ni sortie de `docker compose ps` sur un second PC. L’essai Uvicorn mesure un démarrage de processus local. Le délai de bascule Compose et l’accès depuis un autre PC restent à mesurer. Destination prévue par le workflow : `ghcr.io/<compte>/maintai:<tag>`.

## 5. Comparaison des plateformes

| Critère | Chaîne MaintAI | Kubeflow | Azure Machine Learning |
|---|---|---|---|
| Exécution | PC Docker et runner GitHub | Cluster Kubernetes | Espace de travail Azure, calcul géré ou rattaché |
| Installation et coût | Docker, stockage, minutes CI | Cluster, intégration et exploitation | Calcul, stockage, réseau et endpoints facturés selon l’usage |
| Expériences | MLflow suit paramètres, métriques et modèles. DVC versionne les données. | Runs, métriques et artefacts dans Pipelines | Jobs et suivi MLflow dans l’espace de travail |
| Planification | Déclencheurs Git. Un cron Actions est à ajouter pour une périodicité. | Runs récurrents paramétrés | Jobs de pipeline planifiables |
| Mise en service | Image GHCR, modèle monté, Compose | Service d’inférence sur cluster, par exemple KServe | Endpoint en ligne géré, répartition du trafic |
| Surveillance | Journaux JSONL, /stats et dérive à lancer | Métriques du cluster et collecte applicative à intégrer | Azure Monitor et surveillance du modèle configurable |
| Intérêt pour le projet | Un modèle, un poste et un déploiement manuel | Plusieurs équipes partageant un Kubernetes déjà exploité | Plusieurs déploiements à administrer avec des services gérés |

Je retiens la chaîne du TP tant qu’un seul poste héberge un modèle et qu’un opérateur peut valider chaque version. Kubeflow devient pertinent si plusieurs équipes partagent déjà un cluster. Azure ML se justifie si le projet exige des endpoints gérés, un suivi centralisé et une répartition du trafic qui compensent le coût du service.

**Lectures.** [Kubeflow Pipelines](https://www.kubeflow.org/docs/components/pipelines/concepts/run/), [registre et KServe](https://sdk.kubeflow.org/en/latest/hub/index.html), [déploiement Azure ML](https://learn.microsoft.com/en-us/azure/machine-learning/concept-model-management-and-deployment) et [surveillance Azure ML](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-monitor-model-performance?view=azureml-api-2).

## 6. Décision d’architecture

L’ADR 006 associe l’image versionnée à l’artefact modèle du même run. Revenir en arrière consiste à restaurer cette paire, à relancer Compose, puis à vérifier la version, le chargement et une prédiction. Voir `docs/adr/006-deploiement.md`.

## 7. Questions de compréhension

1. La CI contrôle le style, l’entraînement, les tests définis et la construction de l’image. La recette cible vérifie le réseau réel, les volumes du poste et l’accès des clients.
2. Le tag v* désigne une version distribuable. Les commits et les PR peuvent être testés sans publier une image pour chaque essai.
3. GitHub génère le jeton temporaire du job, disponible sous `secrets.GITHUB_TOKEN`. Le job image a les permissions de lecture du dépôt et d’écriture des paquets.
4. Un service sain peut prédire de travers. Le suivi des entrées détecte certaines dérives. Pour mesurer les erreurs du modèle, il faut rapprocher ses prédictions des pannes réellement observées et recalculer rappel et précision.

## 8. État du rendu Git

L’historique local contient la branche tp7, la branche exos et les versions exécutées. La PR, la CI hébergée, les tags distants et la publication GHCR restent à réaliser sur le dépôt de destination. Le contrôle local `git check-ignore` confirme l’exclusion de `.env`, des modèles, des journaux et du CSV généré.

## 9. Point à approfondir

Quelle taille de fenêtre et quel seuil choisir pour une machine réelle dont les conditions de charge varient selon l’heure ? Une validation sur des données datées, avec incidents confirmés, permettrait de comparer délai de détection et fausses alarmes.
