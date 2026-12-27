# ADR 009 : le seuil par le coût

Date : 27/12/2026 · Auteurs : Hamza Zaidi

## Contexte
Une panne ratée coûte 10 000 DH, une fausse alerte 1 500 DH. L'ancien seuil 0,3 ne tenait pas compte de cette différence.

## Options étudiées
Mesures sur 1 000 relevés de test (136 pannes).

| Option | Rappel / précision | Alertes | Pannes ratées | Coût (DH) |
|---|---|---|---|---|
| 0,30 (avant) | 0,750 / 0,622 | 164 | 34 | 433 000 |
| 0,35 (meilleur F1) | 0,721 / 0,649 | 151 | 38 | 459 500 |
| 0,15 (le moins cher) | 0,875 / 0,500 | 238 | 17 | 348 500 |
| 0,50 | 0,574 / 0,736 | 106 | 58 | 622 000 |


## Décision
Seuil **0,15** : le coût le plus bas de la grille, proche du seuil théorique 1 500 / (1 500 + 10 000) = 0,130.

## Conséquences
- L'atelier reçoit 238 alertes au lieu de 164 pour 1 000 relevés (74 inspections de plus).
- Les pannes ratées passent de 34 à 17 ; l'économie est de 84 500 DH.
- Une alerte sur deux est fausse : il faut le dire à l'équipe pour qu'elle ne les ignore pas.
- À refaire si les coûts, les données ou le modèle changent.
