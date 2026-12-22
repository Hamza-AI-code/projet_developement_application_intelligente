# MaintAI

Application de prédiction de panne à partir de relevés de capteurs, construite pas à pas pendant le cours « Développement et déploiement d'applications intelligentes ».

Les données fournies sont synthétiques : `python -m maintai.dataset` les génère. Elles se remplacent par des données réelles qui gardent les mêmes colonnes.

## Installation

```bash
python -m venv .venv
# Windows (PowerShell) :
.venv\Scripts\Activate.ps1
# Linux / macOS :
source .venv/bin/activate

pip install -r requirements.txt
```

## Données et entraînement

```bash
python -m maintai.dataset      # écrit data/sensors.csv
python -m maintai.train        # écrit models/model.joblib, model_info.json, metrics.json
pytest                          # lance tous les tests
```

## Lancer l'API

```bash
uvicorn maintai.api.main:app --reload
```

Documentation interactive : http://localhost:8000/docs

## Clé API et client web

```bash
cp .env.example .env            # puis changez MAINTAI_API_KEY
uvicorn maintai.api.main:app --reload --env-file .env
python -m http.server 5500 -d web   # dans un second terminal
```

Ouvrez http://localhost:5500 et saisissez la clé définie dans `.env`.

## Interface Streamlit (TP3)

```bash
uvicorn maintai.api.main:app --reload --env-file .env   # terminal 1
python -m streamlit run ui/app.py                        # terminal 2
```

Ouvrez http://localhost:8501, saisissez l'URL de l'API et la clé dans la barre latérale.
Onglet « Données » : le jeu de données ; onglet « Prédiction » : un relevé envoyé à l'API.

## Installer MaintAI comme un package (TP4)

```bash
pip install -r requirements.txt   # versions figées, celles du modèle
pip install -e .                  # installe maintai en mode éditable
maintai-predict 72 6 85 15000     # la commande déclarée dans pyproject.toml
streamlit run ui/app.py           # fonctionne maintenant sans python -m
```

Construire la distribution : `python -m build` écrit `dist/maintai-0.2.0-py3-none-any.whl`.
Le wheel contient le code, pas le modèle : sur une autre machine, indiquez son dossier dans `MAINTAI_MODELS_DIR`.
## Un LLM et la recherche dans les documents (TP8)

Il faut Ollama (https://ollama.com) et deux modèles :

```bash
ollama pull qwen2.5:1.5b            # le modèle de langage (986 Mo)
ollama pull qwen3-embedding:0.6b    # le modèle d'embedding (639 Mo)
```

```bash
python -m maintai.llm "la presse 3 chauffe, 85 °C, et vibre fort depuis ce matin"   # un incident vérifié (JSON)
python -m maintai.rag.index                          # découpe corpus/ et construit index/ (150 mots depuis le TP9)
python -m maintai.rag.index --taille 60 --chevauchement 15
python -m maintai.rag.index --question "Que faire si la vibration dépasse 15 mm/s ?"
python -m maintai.rag.evaluate                       # hit@3 sur rag_eval/questions.jsonl
python -m maintai.rag.evaluate -k 1
```

Ollama sur une autre machine (serveur de la classe) : `MAINTAI_LLM_URL=http://<IP>:11434`.
Les tests n'ont besoin ni d'Ollama ni du réseau : ils utilisent un faux LLM et un faux modèle d'embedding.
