# Compte rendu · TP5 : suivre les entraînements (MLflow) et versionner les données (DVC)

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 27/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP5.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `TP/TP5`)

Dernière ligne de `python -m pytest` après `pip install -r requirements.txt` et `pip install -e .` :

```
5 failed, 27 passed
```

Quels tests échouent, et pourquoi ?

Les 5 tests de `tests/test_tracking.py` : `log_run` n'est pas écrite, elle renvoie `""` et n'enregistre aucun run dans MLflow.

Avant `pip install -e .`, où pointait le package `maintai` installé dans l'environnement ? Et après ?

Avant : vers le dossier `maintai` du TP4 (installé en mode éditable dans le même environnement). Après : vers le dossier `maintai` du TP5.

## 2. Sprint 1 : MLflow

Votre fonction `log_run` (`maintai/tracking.py`) :

```python
def log_run(params: dict, metrics: dict, model, X_example, data_path: Path) -> str:
    """Enregistre un entraînement : paramètres, version des données, métriques et modèle. Renvoie l'id du run."""
    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run() as run:
        mlflow.log_params(params)
        mlflow.log_param("data_md5", file_md5(data_path))
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(
            model,
            name="model",
            input_example=X_example,
            skops_trusted_types=TRUSTED_TYPES,
        )
    return run.info.run_id
```

Dernière ligne de `python -m pytest` à la fin du sprint 1 :

```
32 passed in 10.92s
```

Vos runs (au moins quatre), relevés dans `mlflow ui` (mode « Model training ») :

| Commande | recall | precision | accuracy |
|---|---|---|---|
| `python -m maintai.train` | 0.75 | 0.622 | 0.904 |
| `python -m maintai.train --C 0.01` | 0.691 | 0.653 | 0.908 |
| `python -m maintai.train --threshold 0.2` | 0.838 | 0.543 | 0.882 |
| `python -m maintai.train --model forest` | 0.728 | 0.562 | 0.886 |
| (votre essai) `--model forest --threshold 0.2` | 0.831 | 0.479 | 0.854 |

Quel run choisiriez-vous pour MaintAI, et pourquoi ? (Rappel : une panne manquée coûte plus cher qu'une fausse alerte.)

Le run `python -m maintai.train --threshold 0.2` (`45b51ca980354e48a4ef10dafbdea028`) : c'est le meilleur recall (0.838), donc le moins de pannes manquées, avec une précision de 0.543. La forêt au même seuil 0,3 (recall 0.728) n'est pas à elle seule meilleure que la régression (recall 0.75).

Dans `mlflow ui`, ouvrez le modèle d'un run. Quelle version de scikit-learn est indiquée dans son `requirements.txt` ? Quel problème du TP4 cela règle-t-il ?

`scikit-learn==1.8.0`. MLflow garde les versions exactes avec le modèle : cela évite l'`InconsistentVersionWarning` du TP4, où une autre version avait été installée.

Où MLflow enregistre-t-il les runs sur votre disque ? Ces fichiers vont-ils dans Git ? Pourquoi ?

Dans le dossier du TP5 : `mlflow.db` (paramètres, métriques) et `mlruns/` (modèles et fichiers). Ils ne vont pas dans Git (`.gitignore`) : ce sont des résultats volumineux, propres à la machine, et non du code.

## 3. Sprint 2 : DVC

Contenu de `data/sensors.csv.dvc` après `dvc add data/sensors.csv` :

```
outs:
- md5: b7fec4274774842dc1f48202c6013490
  size: 121814
  hash: md5
  path: sensors.csv
```

Comparez la valeur `md5` de ce fichier au paramètre `data_md5` de votre dernier run MLflow. Que constatez-vous ?

Pour la v1, le `md5` (`b7fec427`) est identique au `data_md5` des runs v1 (`b7fec427`). Le dernier run (v2) a `data_md5` `31ef5ebb`, comme le reçu de la v2 (`31ef5ebb`). Un run désigne donc exactement une version des données.

Pourquoi `data/sensors.csv` ne va pas dans Git, alors que `data/sensors.csv.dvc` y va ?

Git garderait chaque version entière du fichier pour toujours. Le reçu `.dvc` est minuscule (md5 et taille) et suffit à DVC pour retrouver le fichier.

Après `python -m maintai.dataset --n 8000 --seed 7`, que dit `dvc status` ?

```
data/sensors.csv.dvc:
	changed outs:
		modified:           data/sensors.csv
```

| Version | Commit Git (`git log --oneline`) | md5 (8 premiers caractères) | Nombre de lignes |
|---|---|---|---|
| v1 | `ef6e9a8` | `b7fec427` | 5000 |
| v2 | `9598a98` | `31ef5ebb` | 8000 |

Revenez à la v1 (`git checkout <commit> -- data/sensors.csv.dvc`, puis `dvc checkout`). Combien de lignes contient `data/sensors.csv` ? Puis revenez à la v2.

Sur la v1 : 5000 lignes. De retour sur la v2 : 8000 lignes.

Supprimez `data/sensors.csv` et le dossier `.dvc/cache`, puis lancez `dvc pull`. Que se passe-t-il ?

`dvc pull` récupère le fichier depuis le stockage et le replace dans `data/` : il contient de nouveau 8000 lignes (v2).

## 4. Relier modèle et données

Entraînez un modèle sur la v2. Dans `mlflow ui`, comparez ce run à celui de la v1 avec les mêmes réglages :

| Run | data_md5 (8 caractères) | n_train | recall | precision |
|---|---|---|---|---|
| v1 | `b7fec427` | 4000 | 0.75 | 0.622 |
| v2 | `31ef5ebb` | 6400 | 0.741 | 0.65 |

Peut-on dire que le modèle v2 est « meilleur » ? Pourquoi faut-il être prudent en comparant deux runs entraînés sur des données différentes ?

Le recall passe de 0.75 à 0.741 (écart -0.009). On ne peut pas conclure que le modèle v2 est meilleur : les deux runs sont évalués sur des jeux de test différents. Il faudrait comparer les deux modèles sur un même jeu de test.

## 5. Décision : l'ADR 004

Dans `docs/adr/004-choix-du-modele.md` : le modèle et le seuil retenus, à partir de votre tableau MLflow. Indiquez l'identifiant du run et le `data_md5` de la version des données utilisée.

## 6. Questions de compréhension

1. Quelle différence entre Git, DVC et MLflow ? Que versionne chacun ?
   Git versionne le code et les reçus `.dvc` ; DVC versionne les fichiers de données (cache et stockage) ; MLflow enregistre les entraînements : paramètres, métriques et modèles.
2. Pourquoi le stockage DVC est-il ajouté avec `--local` dans ce TP ? Que faudrait-il pour que tout le groupe partage les mêmes données ?
   Le chemin est un dossier de mon PC : `--local` l'écrit dans `.dvc/config.local`, ignoré par Git. Pour partager, il faudrait un stockage commun (S3, Google Drive, serveur), déclaré sans `--local`, avec les accès pour chaque membre.
3. Livrer un modèle, c'est trois choses (TP4). Lesquelles, et où sont-elles maintenant ?
   Le code (Git et le wheel), les données (reçu dans Git, fichier dans le stockage DVC) et le modèle (run MLflow, avec ses versions exactes).

## 7. Le rendu Git

- Lien de la pull request : …
- Le tag `tp5` existe sur GitHub : oui / non
- `git status` avant le commit : `mlflow.db`, `mlruns/`, `data/sensors.csv` ou `.dvc/cache` apparaissaient-ils ? oui / non

## 8. Ce qui reste flou

…
