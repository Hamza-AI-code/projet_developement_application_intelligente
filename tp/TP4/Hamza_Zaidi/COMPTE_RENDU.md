# Compte rendu · TP4 : MaintAI devient un package Python

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 27/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP4.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `TP/TP4`, avec son propre `.venv`)

Dernière ligne de `python -m pytest` juste après `pip install -r requirements.txt` :

```
2 failed, 25 passed in 4.63s
```

Quels sont les deux tests qui échouent, et pourquoi ?

`test_installed_version_matches_the_code` et `test_command_is_declared` (`tests/test_package.py`). Le package n'est pas encore installé (pas de métadonnées pour `maintai`) et la commande `maintai-predict` n'est pas déclarée.

## 2. Sprint 1 : `pyproject.toml` et `pip install -e .`

Vos sections `dependencies` et `[project.scripts]` :

```toml
dependencies = [
    "numpy>=2.0",
    "pandas>=2.2",
    "scikit-learn>=1.5",
    "joblib>=1.4",
    "httpx>=0.27",
]

[project.scripts]
maintai-predict = "maintai.cli:main"
```

Pourquoi `pytest` et `fastapi` ne sont-ils pas dans `dependencies` ?

Le code de base n'en a pas besoin pour faire une prédiction. `pytest` sert au développement (groupe `dev`) et `fastapi` à l'API (groupe `api`) : on les installe seulement si besoin, avec `pip install -e .[api,dev]`.

Sortie de `pip show maintai` (les quatre premières lignes) :

```
Name: maintai
Version: 0.2.0
Summary: Prédiction de panne à partir de relevés de capteurs.
Home-page:
```

Dernière ligne de `python -m pytest` à la fin du sprint 1 :

```
27 passed in 1.99s
```

Placez-vous dans un autre dossier (`cd %TEMP%`) et lancez `maintai-predict 72 6 85 15000`, puis `python -c "import maintai; print(maintai.__file__)"`. Qu'affichent ces deux commandes ? Où Python trouve-t-il le code de `maintai` ?

`maintai-predict` affiche « Probabilité de panne : 95 % (ALERTE) ». La seconde commande affiche le chemin `.../maintai/__init__.py` **dans le dossier du projet**, pas dans `site-packages` : en mode éditable, Python lit directement le code source.

Modifiez le message affiché par `maintai/cli.py`, puis relancez `maintai-predict` sans réinstaller. Le changement est-il visible ? Pourquoi ?

Oui : « Risque de panne : 95 % (ALERTE) » s'affiche sans réinstaller, car `pip install -e .` pointe vers les fichiers du projet. (Message remis comme avant ensuite.)

## 3. Sprint 2 : construire et installer le wheel

Sortie de `dir dist` après `python -m build` :

```
maintai-0.2.0-py3-none-any.whl   11585 octets
maintai-0.2.0.tar.gz             12351 octets
```

Contenu du wheel (`tar -tf dist\maintai-0.2.0-py3-none-any.whl`). Le modèle, les tests et `ui/` y sont-ils ? Pourquoi ?

```
maintai/__init__.py
maintai/cli.py
maintai/client.py
maintai/config.py
maintai/data.py
maintai/dataset.py
maintai/predict.py
maintai/train.py
maintai/api/__init__.py
maintai/api/main.py
maintai/api/schemas.py
maintai/api/security.py
maintai-0.2.0.dist-info/METADATA
maintai-0.2.0.dist-info/WHEEL
maintai-0.2.0.dist-info/entry_points.txt
maintai-0.2.0.dist-info/top_level.txt
maintai-0.2.0.dist-info/RECORD
```

Non : ni le modèle, ni les tests, ni `ui/`. `include = ["maintai*"]` ne met que le dossier `maintai/` dans le package ; le modèle est un fichier produit par l'entraînement.

Dans un environnement neuf (`%TEMP%\essai`), installez le wheel et lancez `maintai-predict` :

| Étape | Ce qui s'affiche |
|---|---|
| sans `MAINTAI_MODELS_DIR` | « Modèle introuvable : .../site-packages/models/model.joblib », puis « Entraînez-le (python -m maintai.train) ou indiquez son dossier dans MAINTAI_MODELS_DIR. » (code 1) |
| avec `MAINTAI_MODELS_DIR` vers vos `models` | `InconsistentVersionWarning` (version 1.8.0 lue avec 1.10.0), puis « Probabilité de panne : 95 % (ALERTE) » |
| après `pip install scikit-learn==1.8.0` | « Probabilité de panne : 95 % (ALERTE) », sans avertissement |

D'où vient l'avertissement `InconsistentVersionWarning` ? Quelle ligne de `models/model_info.json` permet de le comprendre ?

Le wheel demande seulement `scikit-learn>=1.5` : l'environnement neuf a installé la 1.10.0, alors que le modèle a été entraîné avec la 1.8.0. La ligne `"sklearn_version": "1.8.0"` de `models/model_info.json` le montre.

## 4. Questions de compréhension

1. Quelle différence entre `requirements.txt` et la liste `dependencies` de `pyproject.toml` ?
   `requirements.txt` fige des versions exactes (`==`) pour reproduire le même environnement. `dependencies` donne des versions minimales (`>=`) des bibliothèques nécessaires au package.
2. Quelle différence entre `pip install -e .` et `pip install dist\maintai-0.2.0-py3-none-any.whl` ?
   `-e` installe un lien vers le code source : les modifications sont visibles tout de suite. Le wheel copie le code dans `site-packages` : il faut reconstruire et réinstaller après une modification.
3. Qu'est-ce qu'un « point d'entrée » (`[project.scripts]`) ? Où pip crée-t-il le fichier `maintai-predict.exe` ?
   Une commande du terminal reliée à une fonction Python (ici `maintai.cli:main`). pip crée `maintai-predict.exe` dans le dossier `Scripts` de l'environnement (`.venv\Scripts\`).

## 5. Le rendu Git

- Lien de la pull request : …
- Le tag `tp4` existe sur GitHub : oui / non
- `git status` avant le commit : `dist/`, `build/` ou `maintai.egg-info/` apparaissaient-ils ? oui / non

## 6. Ce qui reste flou

…
