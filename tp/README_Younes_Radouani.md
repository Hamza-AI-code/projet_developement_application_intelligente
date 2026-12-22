# MaintAI · Travaux pratiques de Younes Radouani

EMSI Casablanca · 5IA G2 · Développement et déploiement d’applications intelligentes

Chaque dossier présente une version autonome de la même application de maintenance prédictive. Le TP10 contient la démonstration finale. Voir aussi la [synthèse du projet](Projet_Younes_Radouani.md).

| TP | Code et installation | Compte rendu | Tests réussis |
|---|---|---|---:|
| 0 | [Modèle de panne et seuil](TP0/Younes_Radouani/) | [Lire le TP0](TP0/Younes_Radouani/COMPTE_RENDU.md) | 6 |
| 1 | [API FastAPI](TP1/Younes_Radouani/) | [Lire le TP1](TP1/Younes_Radouani/COMPTE_RENDU.md) | 13 |
| 2 | [Authentification et client web](TP2/Younes_Radouani/) | [Lire le TP2](TP2/Younes_Radouani/COMPTE_RENDU.md) | 18 |
| 3 | [Interface Streamlit](TP3/Younes_Radouani/) | [Lire le TP3](TP3/Younes_Radouani/COMPTE_RENDU.md) | 23 |
| 4 | [Paquet Python et distribution](TP4/Younes_Radouani/) | [Lire le TP4](TP4/Younes_Radouani/COMPTE_RENDU.md) | 27 |
| 5 | [MLflow et DVC](TP5/Younes_Radouani/) | [Lire le TP5](TP5/Younes_Radouani/COMPTE_RENDU.md) | 32 |
| 6 | [Docker et Compose](TP6/Younes_Radouani/) | [Lire le TP6](TP6/Younes_Radouani/COMPTE_RENDU.md) | 38 |
| 7 | [Intégration continue et supervision](TP7/Younes_Radouani/) | [Lire le TP7](TP7/Younes_Radouani/COMPTE_RENDU.md) | 52 |
| 8 | [Extraction et recherche documentaire](TP8/Younes_Radouani/) | [Lire le TP8](TP8/Younes_Radouani/COMPTE_RENDU.md) | 73 |
| 9 | [Assistant, citations et contrôle d’accès](TP9/Younes_Radouani/) | [Lire le TP9](TP9/Younes_Radouani/COMPTE_RENDU.md) | 102 |
| 10 | [Coût des décisions et évaluation](TP10/Younes_Radouani/) | [Lire le TP10](TP10/Younes_Radouani/COMPTE_RENDU.md) | 133 |

## Reproduction

Cloner le dépôt et ouvrir le dossier individuel du TP choisi. Créer un environnement Python distinct à chaque changement de version, installer les dépendances du README et, à partir du TP4, exécuter `python -m pip install -e .`. Lancer `python -m pytest -q`. Les 517 succès cumulés incluent les tests repris d’une étape à l’autre.

Les TP0 à 2, 6 et 8 ont été reconstitués à partir des étapes voisines et des tests disponibles. Les configurations CI sont conservées dans docs/ci.yml pour examen, sans modifier les workflows communs. Docker et Ollama n’ont pas été exécutés lors de cette vérification. Les journaux et captures historiques des TP3 et 4 sont liés depuis le dépôt individuel.
