# TP1 · Servir le modèle avec FastAPI

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

REST définit un style d’interface HTTP. FastAPI implémente les routes et génère le contrat OpenAPI à partir des types Pydantic. Uvicorn charge l’objet ASGI `app` du module `maintai.api.main`. Le chargement du modèle au démarrage évite de relire les fichiers à chaque prédiction.

Après entraînement et lancement du serveur selon le README, ouvrir [Swagger UI](http://localhost:8000/docs) ou exécuter ces requêtes.

```bash
curl http://localhost:8000/health
curl -H "Content-Type: application/json" -d @releve.json http://localhost:8000/v1/predict
curl -H "Content-Type: application/json" -d @releve_invalide.json http://localhost:8000/v1/predict
```

Avec TestClient, le relevé valide (72,5 °C, vibration 6,1 mm/s, charge 85 %, 15 000 h) donne HTTP 200, une probabilité de 0,9553 et une alerte au seuil 0,30. La réponse JSON inclut la version du modèle. La sérialisation permet au client de lire ce résultat sans charger scikit-learn.

Le relevé à 500 °C est rejeté en 422 avant l’inférence. Un modèle absent laisse la sonde de santé accessible avec `model_loaded=false` et produit 503 à la prédiction. Les 13 tests passent.

[Décision technique 002](docs/adr/002-validation.md) · [Installation](README.md)
