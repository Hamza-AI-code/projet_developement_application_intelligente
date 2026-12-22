# TP0 · Détecter une panne à partir des capteurs

Younes Radouani · EMSI Casablanca · 5IA G2 · Travail individuel · 22 décembre 2026

## Expérience

Le jeu synthétique de 5 000 observations (graine 42) est séparé en 4 000 observations d’apprentissage et 1 000 de test avec stratification. La standardisation et la régression logistique sont ajustées ensemble sur l’apprentissage. Les probabilités du même modèle sont ensuite comparées à trois seuils.

| Règle | Exactitude | Rappel | Précision |
|---|---:|---:|---:|
| Aucune alerte | 86,4 % | 0 % | — |
| 0,50 | 91,4 % | 57,4 % | 73,6 % |
| 0,30 | 90,4 % | 75,0 % | 62,2 % |
| 0,20 | 88,2 % | 83,8 % | 54,3 % |

Sur 136 pannes, la référence en manque 136 et le seuil 0,30 en manque 34. L’exactitude seule masque le déséquilibre des classes. Le rappel mesure les pannes détectées et la précision la fraction d’alertes justifiées. Pour un déploiement, il faudrait choisir le seuil sur un jeu de validation puis effectuer un contrôle temporel sur de vraies machines.

## Reproduction

Exécuter les deux modules du README puis les tests (6 réussis). Pour refaire la comparaison dans Python, utiliser les mêmes données pour les trois appels.

```python
from maintai.train import build_model, evaluate
from maintai.dataset import make_dataset
from maintai.data import split
X, Xt, y, yt = split(make_dataset(n=5000, seed=42))
modele = build_model().fit(X, y)
for seuil in (0.50, 0.30, 0.20):
    print(evaluate(modele, Xt, yt, seuil))
```

[Décision technique 001](docs/adr/001-seuil.md) · [Installation](README.md)
