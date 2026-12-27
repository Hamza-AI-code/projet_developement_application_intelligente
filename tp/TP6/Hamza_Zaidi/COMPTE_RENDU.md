# Compte rendu · TP6 : conteneuriser MaintAI (Docker, Docker Compose)

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 27/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP6.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `TP/TP6`)

Sortie de `docker run hello-world` (première ligne) et de `docker version` (lignes Client et Server) :

```
Hello from Docker!
Client: Docker Engine - Community Version:           29.10.2
Server: Docker Desktop 4.103.0 (249122) Version:          29.10.2
```

Dernière ligne de `python -m pytest` après la mise en place :

```
5 failed, 33 passed in 12.91s
```

## 2. Image et conteneur (pendant le premier build)

1. Quelle différence entre une image et un conteneur ?
   L'image est le résultat figé du Dockerfile (système, Python, bibliothèques, code). Le conteneur est une instance de cette image qui tourne, isolée, avec ses fichiers et son réseau. Une image peut lancer plusieurs conteneurs.
2. Pourquoi `COPY requirements-docker.txt` est-il placé avant `COPY maintai` ?
   Docker réutilise les couches jusqu'à la première qui change. Les bibliothèques changent rarement : l'installation reste en cache quand seul le code change.
3. Pourquoi `requirements-docker.txt` contient-il `scikit-learn==1.8.0` et pas `scikit-learn>=1.5` ?
   Le modèle a été enregistré avec la 1.8.0. Une autre version peut donner `InconsistentVersionWarning` ou un résultat incorrect (vu au TP4).
4. Pourquoi ni `mlflow`, ni `dvc`, ni `pytest` dans l'image ?
   L'image sert le modèle : elle n'entraîne pas et ne teste pas. Sans ces outils, elle est plus petite, plus rapide à construire et contient moins de code à sécuriser.

## 3. Sprint 1 : le Dockerfile

Votre `Dockerfile` :

```dockerfile
# Image de MaintAI : le code et ses bibliothèques, sans les données ni le modèle.
# Construire : docker build -t maintai:0.4.0 .

FROM python:3.11-slim
WORKDIR /app

# Les bibliothèques d'abord : cette couche lente reste en cache
COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

COPY maintai ./maintai
COPY ui ./ui

ENV MAINTAI_MODELS_DIR=/app/models \
    MAINTAI_DATA_PATH=/app/data/sensors.csv

EXPOSE 8000
CMD ["uvicorn", "maintai.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

| Build | Durée | Taille de l'image (`docker images`) |
|---|---|---|
| premier build | 367 s | 1.14GB |
| après une modification de `maintai/predict.py` | 20 s | 1.14GB |

Que signifie `CACHED` dans le journal du second build ?

La couche n'a pas été reconstruite : Docker a réutilisé celle du build précédent, car son instruction et ses fichiers n'ont pas changé. Couches marquées CACHED au second build : 3.

## 4. Sprint 1 : lancer un conteneur

Votre commande `docker run` :

```
docker run -d --name maintai-api -p 8000:8000 --env-file .env -v "%cd%\models:/app/models:ro" maintai:0.4.0
```

| Essai | Réponse |
|---|---|
| `GET /health` | `200 {"status":"ok","model_loaded":true}` |
| `POST /v1/predict` sans clé | `401 {"detail":"Clé API absente ou invalide"}` |
| `POST /v1/predict` avec la clé | `200 {"failure_probability":0.9475,"alert":true,"threshold":0.3,"model_version":"2026-12-27T21:32:14Z"}` |

**Piège 1.** Sans l'option `-v ...models...`, que répondent `/health` et `/v1/predict` ? Pourquoi ?

`/health` : `200 {"status":"ok","model_loaded":false}`. `/v1/predict` : `503 {"detail":"Modèle non chargé : lancez python -m maintai.train puis redémarrez l'API"}`. Sans le volume, le conteneur n'a pas le modèle : il n'est pas dans l'image.

**Piège 2.** Avec `--host 127.0.0.1`, que disent `docker logs test` et `http://localhost:8002/health` ? Pourquoi ?

`docker logs test` :

```
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

`http://localhost:8002/health` : `pas de réponse (Remote end closed connection without response)`. L'API écoute sur 127.0.0.1, c'est-à-dire dans le conteneur seulement : le port publié ne peut pas la joindre.

## 5. Sprint 2 : Docker Compose

Votre `compose.yaml` :

```yaml
# MaintAI en deux conteneurs : l'API et l'interface Streamlit.
# Lancer : docker compose up --build      Arrêter : docker compose down

services:
  api:
    build: .
    image: maintai:0.4.0
    env_file: .env                     # MAINTAI_API_KEY, comme au TP2
    ports:
      - "8000:8000"                    # PC:conteneur
    volumes:
      - ./models:/app/models:ro

  ui:
    image: maintai:0.4.0
    command: ["python", "-m", "streamlit", "run", "ui/app.py",
              "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
    environment:
      MAINTAI_API_URL: http://api:8000
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data:ro
    depends_on:
      - api
```

Sortie de `docker compose ps` :

```
NAME                IMAGE           COMMAND                  SERVICE   CREATED          STATUS         PORTS
hamza_zaidi-api-1   maintai:0.4.0   "uvicorn maintai.api…"   api       18 seconds ago   Up 5 seconds   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
hamza_zaidi-ui-1    maintai:0.4.0   "python -m streamlit…"   ui        6 seconds ago    Up 3 seconds   0.0.0.0:8501->8501/tcp, [::]:8501->8501/tcp
```

Quelle URL affiche la barre latérale de l'interface ? D'où vient-elle ?

`http://api:8000`. Elle vient de la variable `MAINTAI_API_URL`, définie dans `compose.yaml` et lue par `ui/app.py` avec `os.getenv`.

Résultat des deux commandes `docker compose exec ui ...` (avec `api` puis avec `localhost`). Pourquoi la seconde échoue-t-elle ?

```
api       : {"status":"ok","model_loaded":true}
localhost : httpx.ConnectError: [Errno 111] Connection refused
```

Dans le conteneur `ui`, `localhost` désigne ce conteneur lui-même, où rien n'écoute sur le port 8000. Dans le navigateur, `localhost` est mon PC, où le port est publié.

Dernière ligne de `python -m pytest` à la fin du sprint 2 :

```
38 passed in 11.46s
```

## 6. Décision : l'ADR 005

Dans `docs/adr/005-image-docker.md`. Résumez ici votre décision en deux phrases :

Le modèle n'est pas dans l'image : il arrive par un volume en lecture seule, ce qui permet de le changer sans reconstruire. Les données, le modèle, le secret `.env`, les tests et les fichiers MLflow et DVC restent hors de l'image.

## 7. Questions de compréhension

1. Qu'est-ce qui entre dans l'image, et qu'est-ce qui arrive au lancement ? Donnez le moyen pour chaque élément.
   Dans l'image (`COPY`, `RUN`) : Python, les bibliothèques, `maintai/` et `ui/`. Au lancement : le modèle et les données par des volumes (`-v` ou `volumes:`), la clé par `--env-file` ou `env_file:`, les ports par `-p` ou `ports:`.
2. Pourquoi la clé API n'est-elle jamais dans l'image ?
   Une image se partage : toute personne qui la récupère pourrait lire la clé dans ses couches. La clé est donc donnée au lancement.
3. Livrer un modèle (TP4, TP5) : qu'est-ce que Docker ajoute à la liste ?
   L'environnement d'exécution complet : le système, la version de Python et les bibliothèques, décrits par le Dockerfile, en plus du code, des données, du modèle et de ses versions.

## 8. Le rendu Git

- Lien de la pull request : …
- Le tag `tp6` existe sur GitHub : oui / non
- `git status` avant le commit : `.env`, `models/` ou `data/*.csv` apparaissaient-ils ? oui / non

## 9. Ce qui reste flou

…
