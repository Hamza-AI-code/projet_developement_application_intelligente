# ADR 004 : choix du modèle et du seuil

Date : 27/12/2026 · Auteurs : Hamza Zaidi (G2 CFC)

## Contexte
MaintAI doit signaler les pannes. Une panne manquée coûte plus cher qu'une fausse alerte : le recall est prioritaire.

## Options étudiées
| Run | recall | precision | accuracy |
|---|---|---|---|
| python -m maintai.train | 0.75 | 0.622 | 0.904 |
| python -m maintai.train --C 0.01 | 0.691 | 0.653 | 0.908 |
| python -m maintai.train --threshold 0.2 | 0.838 | 0.543 | 0.882 |
| python -m maintai.train --model forest | 0.728 | 0.562 | 0.886 |
| `--model forest --threshold 0.2` | 0.831 | 0.479 | 0.854 |

## Décision
`python -m maintai.train --threshold 0.2` (seuil 0.2) : le meilleur recall du tableau.

- Identifiant du run : `45b51ca980354e48a4ef10dafbdea028`
- data_md5 : `b7fec4274774842dc1f48202c6013490`

## Conséquences
Moins de pannes manquées, au prix de plus de fausses alertes (précision 0.543 contre 0.622 avec les réglages par défaut). À surveiller : la dérive des données et le nombre de fausses alertes.
