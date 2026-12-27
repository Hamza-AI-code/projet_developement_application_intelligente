# Fiche du modèle : MaintAI, prédiction de panne

Version : 1.0.0 · Date : 27/12/2026 · Équipe : Hamza Zaidi

## Ce que fait le modèle
Il reçoit un relevé de quatre capteurs d'une machine et rend une probabilité de panne, avec une alerte si elle atteint le seuil. Le modèle est une régression logistique sur des variables standardisées (scikit-learn). Le chef d'équipe décide de la suite : le modèle ne commande aucune machine.

## Données
Données **synthétiques**, générées par `maintai/dataset.py` (5 000 relevés, graine 42).

| Variable | Sens | Unité |
|---|---|---|
| temperature_c | température du moteur | °C |
| vibration_mm_s | vitesse de vibration | mm/s |
| load_pct | charge | % de la capacité nominale |
| runtime_hours | heures de fonctionnement cumulées | h |

Cible : `failure` (1 = panne), 13,6 % des relevés. Découpage stratifié : 4 000 pour l'entraînement, 1 000 pour le test.

## Performances
Jeu de test (1 000 relevés, 136 pannes), seuil 0,15.

| | Rappel | Précision | F1 | Exactitude |
|---|---|---|---|---|
| MaintAI | 0,875 | 0,500 | 0,636 | 0,864 |
| Jamais de panne | 0,000 | 0,000 | 0,000 | 0,864 |

## Seuil d'alerte
Seuil utilisé : 0,15

Choisi par le coût (ADR 009) : panne ratée 10 000 DH, fausse alerte 1 500 DH. Pour 1 000 relevés : 17 pannes ratées et 119 fausses alertes, soit 348 500 DH (433 000 DH à 0,3).

## Ce qui compte pour le modèle
| Variable | Coefficient | Importance par permutation |
|---|---|---|
| vibration_mm_s | 2,164 | 0,519 |
| temperature_c | 1,370 | 0,171 |
| load_pct | 1,248 | 0,162 |
| runtime_hours | 0,718 | 0,055 |

Pour une alerte, `/v1/explain` montre ce que chaque variable ajoute au logit par rapport à un relevé moyen.

## Limites
1. Les données sont synthétiques : les performances ne disent rien d'un atelier réel.
2. Seulement quatre variables : pas de type de machine, d'âge des pièces ni d'historique de maintenance.
3. Le modèle est linéaire sur le logit : il ne voit pas les interactions entre variables.
4. Hors des plages d'entraînement, la probabilité n'est pas fiable.
5. Le seuil a été choisi sur le jeu de test : le coût annoncé est un peu optimiste. Un jeu de validation séparé serait préférable.
6. À 0,15, une alerte sur deux est une fausse alerte.

## Usage prévu
Aider à choisir les machines à inspecter en priorité. Il ne doit pas servir à arrêter automatiquement une machine, à remplacer les contrôles de sécurité ou la consignation, ni à conclure qu'une machine sans alerte est sûre.
