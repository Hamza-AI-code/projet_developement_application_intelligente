# TP2 · Protéger la prédiction et connecter le client web

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

Le formulaire servi sur le port 5500 transmet le relevé en JSON vers le port 8000. Les origines diffèrent par le port. Pour la requête préalable OPTIONS, le serveur doit autoriser l’origine locale et les en-têtes Content-Type et X-API-Key. CORS encadre les navigateurs. Un client en ligne de commande peut appeler directement le serveur, qui doit donc vérifier chaque clé.

## Essai reproductible

Définir une clé locale dans `.env` à partir de l’exemple et la saisir dans le formulaire. Pour tester en shell, exporter la même variable dans le terminal du client.

```bash
curl -i http://localhost:8000/health
curl -i -H "Content-Type: application/json" -d @releve.json http://localhost:8000/v1/predict
curl -i -H "X-API-Key: $MAINTAI_API_KEY" -H "Content-Type: application/json" -d @releve.json http://localhost:8000/v1/predict
```

Avec TestClient, la santé est publique et confirme le chargement. La prédiction sans clé renvoie 401. Avec la clé de test, elle renvoie 200 et 0,9553 comme au TP1. Une clé erronée ne doit pas indiquer la valeur attendue. Les 18 tests passent. L’affichage du formulaire reste à contrôler dans un navigateur.

[Décision technique 003](docs/adr/003-acces.md) · [Installation](README.md)
