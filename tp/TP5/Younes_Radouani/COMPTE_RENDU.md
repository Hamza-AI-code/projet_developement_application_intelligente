# TP5 · Suivre les expériences et versionner les données

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

## Installation et suivi

Avant correction, 8 échecs et 24 succès. Deux échecs concernaient l’installation du paquet, cinq le suivi des expériences et un le transport HTTP de l’environnement. L’installation isolée du paquet local et la correction de [log_run](maintai/tracking.py) ont abouti à 32 succès. Pour vérifier la provenance du module après une installation éditable, lancer `python -c "import maintai; print(maintai.__file__)"` depuis un autre dossier.

Chaque appel ouvre une expérience MaintAI, journalise les paramètres, calcule le MD5 du CSV par blocs, enregistre les métriques et le pipeline avec un exemple d’entrée. MLflow conserve le modèle avec ses dépendances dont scikit-learn 1.8.0. Cela permet de recréer l’environnement compatible avec le modèle du TP4. Les données de suivi SQLite et les artefacts générés restent locaux.

## Six entraînements réalisés

Les options se passent à `python -m maintai.train`. Les identifiants sont abrégés dans le tableau.

| Version | Option | Run | Train | Rappel | Précision | Exactitude |
|---|---|---|---:|---:|---:|---:|
| v1 | défaut | 465e9ec6 | 4000 | 0,750 | 0,622 | 0,904 |
| v1 | --C 0.01 | aefa3301 | 4000 | 0,691 | 0,653 | 0,908 |
| v1 | --threshold 0.2 | e596c8f3 | 4000 | 0,838 | 0,543 | 0,882 |
| v1 | --model forest | 9ee9e4b3 | 4000 | 0,728 | 0,562 | 0,886 |
| v1 | --threshold 0.15 | 9a47cfd5 | 4000 | 0,875 | 0,500 | 0,864 |
| v2 | défaut | 8651bcc5 | 6400 | 0,741 | 0,650 | 0,916 |

À réglages identiques, la précision augmente de 2,8 points et le rappel baisse de 0,9 point. La graine et les observations de test changent aussi. Un jeu de test externe commun permettrait d’isoler l’effet du volume d’apprentissage.

## Contrôle de la filiation

| Version | Commit du fork | data_md5 confirmé dans SQLite et DVC | Relevés |
|---|---|---|---:|
| v1 | b4a2d850 | b7fec4274774842dc1f48202c6013490 | 5000 |
| v2 | a8762d06 | 31ef5ebb63ef2331a31dfe009ef8796a | 8000 |

Après régénération avec la graine 7, `dvc status` signale `modified: data/sensors.csv`. Le retour au pointeur v1 puis `dvc checkout` restaure 5 001 lignes avec l’en-tête. Après retour à v2 et déplacement du CSV et du cache, `dvc pull` restaure une copie identique octet par octet (contrôle avec cmp).

Git suit le code et le petit pointeur DVC. DVC associe ce pointeur aux données volumineuses. MLflow relie code d’entraînement, données, paramètres et résultats. Pour une livraison il faut réunir le code, le modèle appris et son environnement compatible. Le chemin du stockage local est propre à la machine et reste dans config.local. Un stockage d’équipe demanderait une destination commune et des droits individuels.

Les fichiers générés et le cache sont exclus du rendu. La branche rassemble les TP sans créer de tag générique dans le dépôt collectif. La valeur économique des défauts manqués reste à estimer.

[Décision technique 004](docs/adr/004-choix-du-modele.md) · [Installation](README.md)
