# ADR 005 : contenu de l'image Docker

Date : 27/12/2026 · Auteurs : Hamza Zaidi (G2 CFC)

## Contexte
MaintAI doit tourner sur un serveur sans environnement Python préparé. Le modèle change sans que le code change, et la clé API est secrète.

## Décision 1 : le modèle arrive par un volume
1. **Volume `./models:/app/models:ro`** (retenu) : on change de modèle sans reconstruire, et l'image reste indépendante de l'entraînement. En échange, il faut fournir le dossier au lancement, sinon `/health` indique que le modèle n'est pas chargé.
2. Modèle dans l'image : une seule chose à déployer et une version figée, mais chaque nouveau modèle demande un nouveau build.

## Décision 2 : ce que `.dockerignore` laisse dehors
1. **Exclure** `data/`, `models/`, `.env`, `mlflow.db`, `mlruns/`, `.dvc/`, `tests/`, `.venv/` et les caches (retenu) : image plus petite, pas de secret ni de données dans ses couches.
2. Tout copier : aucune liste à tenir, mais la clé et les données partiraient avec l'image.

## Conséquences
La même image sert l'API et l'interface. À surveiller : la compatibilité entre la version de scikit-learn de l'image et celle qui a écrit le modèle.
