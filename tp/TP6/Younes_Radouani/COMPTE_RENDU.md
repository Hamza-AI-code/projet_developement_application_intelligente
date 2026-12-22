# TP6 · Déployer l’API et Streamlit avec Compose

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

## Exécution

Créer un environnement selon le README, générer les données et entraîner le modèle localement. Copier `.env.example` dans `.env` et remplacer la valeur d’exemple par une clé locale. Dans le dossier du TP, lancer les commandes suivantes.

```bash
docker compose config --quiet
docker compose up --build -d
docker compose ps
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8501/_stcore/health
curl -fsS -H "X-API-Key: $MAINTAI_API_KEY" -H "Content-Type: application/json" -d @releve.json http://localhost:8000/v1/predict
docker compose down
```

Exporter la même clé dans le terminal de curl. Le navigateur ouvre localhost:8501 et le serveur Streamlit appelle http://api:8000 via le DNS de Compose. Dans le conteneur UI, localhost désigne l’UI elle-même. L’ordre de démarrage défini par depends_on ne garantit pas que le modèle soit prêt.

## Diagnostic

Si la sonde répond mais indique model_loaded=false, vérifier les fichiers du dossier models, le montage en lecture seule et la version de scikit-learn. Une réponse 401 oriente vers la clé. En cas de connexion refusée, consulter `docker compose logs api ui` et les ports publiés.

Les 38 tests passent, dont les contrôles statiques des fichiers de déploiement. Hors conteneur, TestClient a vérifié la version 0.4.0, le refus sans clé et la réponse 200 avec une probabilité de 0,9475 pour releve.json. Docker étant indisponible, la construction et le démarrage des deux conteneurs restent à vérifier.

[Décision technique 005](docs/adr/005-conteneurs.md) · [Installation](README.md)
