# TP7 · Exercices de la séance 9

**Younes Radouani · 5IA G2**

## 1. Diagnostiquer quatre variantes de CI

**Prévision.** Sous Linux, le mauvais chemin empêche la première commande. Une dépendance manquante laisse partir l’image trop tôt. Une mauvaise référence bloque la publication du tag. Une tabulation empêche de lire le workflow.

| Variante et ligne | Effet attendu dans Actions | Résultat de pytest sur test_ci.py |
|---|---|---|
| A · ligne 16, TP/tp7 | Le répertoire de travail du premier run est introuvable. | 1 échec, 5 réussites. test_workflow_works_in_the_project_folder |
| B · ligne 42 attendue, needs absent | Le job image peut commencer pendant les tests. | 1 échec, 5 réussites. test_image_is_built_only_after_green_tests |
| C · ligne 51, refs/heads/v | La publication est ignorée sur un tag. | 1 échec, 5 réussites. test_image_is_published_only_for_version_tags_without_a_written_password |
| D · ligne 33, tabulation | Workflow invalide avant tout job. | 5 échecs de lecture YAML, 1 réussite pour Compose. |

B et C peuvent sembler normales sur une PR si l’on regarde seulement la construction de l’image. Les tests structurels fournis les démasquent. B présente le risque le plus grave sur un tag, car une image défectueuse peut être publiée pendant que les tests échouent. C empêche de livrer la version. Chaque variante a été testée isolément, sans push. Sorties dans `resultats/variantes_ci.txt`.

## 2. Nombre de relevés chauds

**Prévision.** En assimilant la moyenne normale à la référence 59,8 °C et l’écart-type à 10 °C, le décalage vaut 1,5k/(n+k) pour n relevés normaux et k relevés à +15 °C. Il dépasse 0,5 lorsque k > n/2. Avec n = 50, il faut 26 relevés chauds. Avec n = 500, il en faut 251.

**Mesure.** Après remise à zéro entre les essais : 50 + 25 donne 0,49 et un code 0. Avec 50 + 26, on obtient 0,52 et un code 1. Un balayage des lots du simulateur, avec les mêmes graines, donne un premier franchissement thermique à **258** pour 500 normaux. Cette dernière valeur est calculée sur les relevés générés, les deux premières sont vérifiées via HTTP.

**Interprétation.** La référence mesurée vaut 59,80226 °C, son écart-type 9,99536 °C. Le générateur est centré sur 60 °C et chaque lot a sa propre moyenne. Si on utilise exactement 60 et 59,8 dans le calcul théorique, le décalage devient (0,2 + 15k/(n+k))/10 et prédit 24 et 236. Ces hypothèses expliquent la différence avec la simulation. Un historique plus long retarde l’alarme.

## 3. Détecter un changement récent

**Prévision.** Après 200 valeurs normales puis 40 chaudes, l’historique complet dilue le signal. Une fenêtre de 100 ou 50 mélange encore les deux régimes. À 30 ou 40, les relevés sont tous chauds et leurs moyennes peuvent fluctuer.

| Fenêtre | Tout (240) | 100 | 50 | 40 | 30 |
|---|---:|---:|---:|---:|---:|
| Écart thermique mesuré | 0,21 | 0,59 | 1,19 | 1,52 | 1,53 |
| Code de sortie | 0 | 1 | 1 | 1 | 1 |

**Choix.** À un relevé par minute, je retiens 40 relevés pour suivre les 40 dernières minutes. Une fenêtre courte réagit vite et fluctue davantage. Une grande fenêtre stabilise la moyenne et masque plus longtemps un changement. L’option `--last N` sélectionne les dernières lignes avant de vérifier le minimum de 30. Le test automatisé couvre les codes 0 et 1.

## 4. Identifier la version du service

**Prévision.** `test_health` compare tout le dictionnaire à deux champs. Ajouter version rend cette égalité fausse. Au retour en 0.5.0, seuls status et model_loaded sont présents.

**Exécution locale.** En 0.5.2 : `{"status":"ok","model_loaded":true,"version":"0.5.2"}`. Après relance du code 0.5.0 sur le même port : `{"status":"ok","model_loaded":true}`. Le document OpenAPI confirme 0.5.0. Pour la vérification Docker sur un autre poste, les commandes sont `docker compose ps` et `curl http://localhost:8000/health` avant et après le changement d’image. Aucune sortie Docker n’a été collectée.

**Compatibilité.** Le test vérifie désormais les trois champs et autorise des ajouts futurs. Renommer status casserait un consommateur qui lit `health()["status"]`. Dans les sources fournies, la page web TP2 et l’interface Streamlit TP3 consomment /v1/predict. Aucune des deux ne lit directement status de /health. La variable JavaScript resp.status désigne le code HTTP.

## 5. Démarrer réellement l’image

**Prévision.** Un module ASGI mal nommé ou un volume modèles absent peut laisser pytest au vert. Dans le second cas, /health peut même répondre 200 avec model_loaded à false.

**Réalisation.** Le job image récupère maintai-modele via actions/download-artifact@v8, monte models en lecture seule, démarre l’image, attend /health et vérifie le modèle puis une prédiction authentifiée. Le script `scripts/smoke.sh` nettoie le conteneur à la sortie. Le relevé utilisé respecte les limites de validation de l’API.

Dans une copie isolée, le remplacement demandé du module dans le Dockerfile laisse passer les 52 tests. En lançant directement le point d’entrée erroné, Uvicorn quitte avec le message :
```text
ERROR:    Error loading ASGI app. Could not import module "maintai.main".
```

**Interprétation.** Les tests Python importent l’application via son chemin valide. Le test du Dockerfile vérifie le port et l’adresse d’écoute, sans lancer sa commande. Le test de fumée ajoute le téléchargement de l’artefact, le temps de démarrage et deux appels HTTP avant publication. Ce coût évite de distribuer une image incapable de prédire. Le push expérimental et l’exécution conteneurisée restent à vérifier sur GitHub et Docker.

## 6. Observer la requête la plus lente

**Prévision.** Le maximum dépasse la moyenne. La première prédiction peut être plus lente à cause de l’initialisation, mais seule la mesure indique son rang.

**Mesures.** Pour 2, 3, 40 et 2,5 ms, la moyenne vaut 11,875 ms, affichée à 11,9, et le maximum vaut 40,0 ms. Sur 100 prédictions HTTP, le journal donne une moyenne de 1,33 ms et un maximum de 5,0 ms à la première prédiction. `/stats` affiche 103 requêtes, 1,4 ms de moyenne, 5,0 ms de maximum et zéro erreur serveur. Il inclut aussi les sondes effectuées avant le lot.

**Interprétation.** Le maximum révèle qu’au moins une requête a été lente. Un p95 résume la latence sous laquelle se trouvent environ 95 % des observations et dépend moins d’un seul pic. Pour le calculer, garder les durées d’une fenêtre ou une distribution agrégée telle qu’un histogramme. La somme, le maximum et l’effectif seuls ne suffisent pas.

## 7. Décider du passage en production

**Prévision.** La préproduction peut révéler un montage de modèle incorrect et un problème de réseau ou de pare-feu spécifique au site. Deux serveurs locaux ont représenté la production en 0.5.0 et le candidat en 0.5.2. Un troisième processus a envoyé les vérifications. L’essai demandé sur trois PC physiques reste à réaliser.

| Critère et commande abrégée | Attendu | Observé sur le candidat |
|---|---|---|
| GET /health | HTTP 200, modèle chargé, version 0.5.2 | Conforme |
| GET /openapi.json | info.version = 0.5.2 | 0.5.2 |
| POST /v1/predict avec clé, releve.json | HTTP 200, probabilité dans [0,1], alerte booléenne | 0,9475 et true |
| Même POST sans clé | HTTP 401 | 401 |

**Décision.** La recette applicative locale est favorable. La mise en service sur le réseau de l’école reste conditionnée à la vérification de l’image et de l’accès depuis un autre PC. Le serveur de production local est resté en marche et a répondu avant et après la recette. Rendre automatique le passage en production correspondrait au déploiement continu. Une validation humaine avant promotion relève de la livraison continue.

## 8. Enquête sur les alertes nocturnes

**Hypothèses initiales.** Une hausse de charge devrait déplacer load_pct. Une usure mécanique pourrait augmenter progressivement les vibrations, éventuellement accompagnées d’une hausse de température. Un biais du capteur ferait apparaître un saut durable de vibration, sans variation comparable des autres entrées. Les prédictions seules ne fournissent aucun diagnostic mécanique certain.

**Périmètre.** Le fichier contient 300 mesures, toutes les cinq minutes, du 24 novembre à 06 h 00 au 25 novembre à 06 h 55 UTC. Cela représente 25 plages horaires de 12 mesures. Le script `scripts/analyse_incident.py` calcule chaque moyenne et la part des alertes avec `resample("1h", on="time")`. Les 25 lignes figurent dans `resultats/incident_par_heure.csv`.

| Groupe | Effectif | Vibration moyenne | Température moyenne | Charge moyenne | Alertes |
|---|---:|---:|---:|---:|---:|
| Avant 21 h UTC | 180 | 3,05 mm/s | 60,46 °C | 59,45 % | 28/180 (15,6 %) |
| À partir de 21 h UTC | 120 | 6,42 mm/s | 59,86 °C | 61,82 % | 63/120 (52,5 %) |

La commande drift signale uniquement vibration_mm_s. Écart de 0,66 sur les 300 mesures, puis 1,83 sur les 40 dernières, code 1 dans les deux cas. Le passage durable à un niveau plus élevé autour de 21 h rend plausible un décalage de mesure. Un défaut mécanique localisé reste possible.

### Note pour la maintenance

1. Une hausse durable des vibrations apparaît autour de 21 h UTC le 24 novembre.
2. La moyenne passe de 3,05 à 6,42 mm/s et les alertes de 15,6 % à 52,5 %.
3. La température et la charge moyennes changent peu sur les deux périodes.
4. Contrôler la fixation du capteur et comparer sa lecture à un instrument indépendant.
5. Si la hausse est confirmée, faire vérifier la machine avant toute décision de réentraînement.
