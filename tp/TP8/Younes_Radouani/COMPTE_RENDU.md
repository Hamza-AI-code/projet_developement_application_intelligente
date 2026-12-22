# TP8 · Extraire un incident et retrouver sa procédure

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

## Du message au formulaire

Le parseur impose une machine, un symptôme dans la liste autorisée, une urgence entière entre 1 et 3 et une température facultative comprise entre −20 et 150 °C. Pour la presse à 85 °C qui vibre, deux symptômes sont plausibles. Un JSON valide ne démontre donc pas à lui seul que le diagnostic est fidèle. Pour le compresseur qui fait du bruit, la température doit rester absente ou nulle.

La route POST /v1/incident reçoit le message après authentification. La validation Pydantic renvoie au modèle le détail d’une première erreur. Après deux sorties invalides, la route répond 502. Une panne du serveur Ollama donne 503. L’injection d’une fonction de test permet de rejouer ces chemins sans dépendance réseau. Elle ne mesure ni la qualité linguistique ni le temps de génération réel.

## Recherche sur les 17 documents

Le score hit@k exige le bon fichier et la présence de la chaîne attendue parmi les k premiers passages. Documents et requêtes doivent partager le même espace vectoriel. Après normalisation L2, un produit scalaire suffit au calcul du cosinus. Une similarité de 0,40 dépend du modèle et du corpus. Il faudrait calibrer un seuil de refus sur des questions pertinentes et hors sujet.

| Mesure locale sur 15 questions | Passages | hit@1 | hit@3 |
|---|---:|---:|---:|
| 30 mots, recouvrement 10 | 120 | 4/15 | 8/15 |
| 150 mots, recouvrement 30 | 22 | 10/15 | 12/15 |

`python mesurer.py` reproduit les [résultats et questions manquées](docs/resultats.json) avec TF-IDF de caractères sur le corpus. Les passages plus longs conservent plus souvent le contexte et l’action attendue. Au rang 3, quatre questions supplémentaires sont résolues. L’échantillon est trop petit pour généraliser.

À titre de comparaison, la [référence pédagogique reprise au TP9](../../TP9/Younes_Radouani/docs/adr/007-taille-des-morceaux.md) donne avec Qwen 8/15 et 12/15 sur les petits passages, puis 10/15 et 13/15 sur les grands. Le nombre de petits passages diffère aussi. Ce rapprochement ne permet pas d’attribuer tout l’écart à l’encodeur.

## Expérience avec Ollama

Après installation des deux modèles du README, exécuter `python mesurer.py --ollama > mesures_ollama.json`. Le script enregistre pour chacun des cinq messages la réponse libre puis contrainte, sa validité au premier essai et son temps de réponse. Il reconstruit ensuite les deux index avec le modèle d’embedding. Répéter après préchauffage pour isoler le chargement initial. Ollama était indisponible ici. Les mesures locales concernent uniquement la recherche lexicale. Les 73 tests hors ligne passent.

[Décision technique 007](docs/adr/007-taille-des-morceaux.md) · [Installation](README.md)
