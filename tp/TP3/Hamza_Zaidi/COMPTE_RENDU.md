# Compte rendu · TP3 : une interface Streamlit pour MaintAI

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 27/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP3.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Mise en place (dans `TP/TP3`)

Dernière ligne de `python -m pytest` juste après la mise en place :

```
5 failed, 18 passed in 2.51s
```

Quels fichiers de tests échouent, et quelle erreur donnent-ils ?

`tests/test_client.py` (3 tests) : `NotImplementedError`, car `MaintaiClient.predict` n'est pas écrite. `tests/test_ui.py` (2 tests) : `IndexError: list index out of range`, car l'interface n'affiche encore aucun indicateur.

## 2. Lancer Streamlit

Lancez d'abord `streamlit run ui/app.py`. Que s'affiche-t-il dans le navigateur ?

```
ModuleNotFoundError: No module named 'maintai'
```

Lancez ensuite `python -m streamlit run ui/app.py`. Pourquoi cette commande fonctionne-t-elle et pas la première ?

`python -m` ajoute le dossier courant (la racine du projet) aux chemins d'import, donc le paquet `maintai` est trouvé. La commande `streamlit` ajoute seulement le dossier du script (`ui/`).

## 3. Sprint 1 : l'onglet « Données »

Votre code de l'onglet « Données » (de `c1, c2, c3 = ...` jusqu'au nuage de points) :

```python
    c1, c2, c3 = st.columns(3)
    c1.metric("Relevés", len(df))
    c2.metric("Taux de panne", f"{df.failure.mean():.1%}")
    c3.metric("Température moyenne", f"{df.temperature_c.mean():.1f} °C")

    variable = st.selectbox("Variable", FEATURES)
    tranches = pd.cut(df[variable], bins=8)
    taux = df.groupby(tranches, observed=True)["failure"].mean()
    # Le milieu de chaque tranche garde les barres dans l'ordre numérique
    taux.index = pd.Index([round(t.mid, 1) for t in taux.index], name=variable)
    st.subheader(f"Taux de panne par tranche de {variable}")
    st.bar_chart(taux)

    st.subheader("Température et vibration")
    nuage = df.assign(panne=df.failure.map({0: "non", 1: "oui"}))
    st.scatter_chart(nuage, x="temperature_c", y="vibration_mm_s", color="panne")
```

| Indicateur | Valeur affichée |
|---|---|
| Relevés | 5000 |
| Taux de panne | 13.6% |
| Température moyenne | 59.8 °C |

Choisissez `vibration_mm_s` dans la liste. Comment évolue le taux de panne quand la vibration augmente ?

Il augmente fortement : environ 3 % dans la tranche la plus basse (0 à 2,8 mm/s), 16 % entre 2,8 et 5,6, 54 % entre 5,6 et 8,3, 77 % entre 8,3 et 11,1. Au-delà, 100 %, mais sur très peu de relevés (27).

Ajoutez un `print("relance")` en haut de `ui/app.py`, puis déplacez un curseur. Que voyez-vous dans le terminal, et qu'est-ce que cela montre sur le fonctionnement de Streamlit ?

`relance` s'affiche au chargement, puis à chaque interaction qui envoie une valeur (saisie de la clé, clic sur « Prédire »). Streamlit réexécute tout le script à chaque interaction. Les curseurs sont dans un `st.form` : les déplacer n'affiche rien tant qu'on ne clique pas sur « Prédire ».

À quoi sert `@st.cache_data` sur la fonction `charger` ?

Il garde en mémoire le résultat de `charger` : le CSV n'est pas relu à chaque réexécution du script.

## 4. Sprint 2 : l'onglet « Prédiction »

Votre méthode `predict` (`maintai/client.py`) :

```python
    def predict(self, reading: dict) -> dict:
        """Envoie un relevé ; lève APIError si l'API refuse, httpx.HTTPError si elle est injoignable."""
        headers = {"X-API-Key": self.api_key} if self.api_key else {}
        r = self.http.post("/v1/predict", json=reading, headers=headers)
        if r.status_code != 200:
            raise APIError(r.status_code, r.json().get("detail"))
        return r.json()
```

Dernière ligne de `python -m pytest` à la fin du sprint 2 :

```
23 passed in 2.49s
```

Avec l'API lancée (`uvicorn maintai.api.main:app --reload --env-file .env`) :

| Essai | Ce qu'affiche Streamlit |
|---|---|
| valeurs par défaut, bonne clé | Probabilité de panne : 95 % ; « ALERTE : risque de panne » |
| valeurs par défaut, fausse clé | Erreur 401 : Clé API absente ou invalide |
| API arrêtée (Ctrl+C dans le terminal d'uvicorn) | API injoignable : [Errno 111] Connection refused |

Le port 8501 n'est pas dans `MAINTAI_CORS_ORIGINS`, et pourtant la prédiction fonctionne. Pourquoi ?

La requête part du processus Python de Streamlit et non du navigateur. CORS est une règle appliquée par le navigateur, elle ne concerne donc pas cet appel.

## 5. Questions de compréhension

1. Dans la page web du TP2, qui envoie la requête à l'API ? Et dans Streamlit ?
   TP2 : le navigateur (le JavaScript de la page, avec `fetch`). TP3 : le serveur Streamlit, en Python (avec `httpx`).
2. Pourquoi les tests de `test_client.py` n'ont-ils pas besoin d'uvicorn ?
   Ils passent le `TestClient` de FastAPI au client (paramètre `http`) : les requêtes vont directement à l'application, sans serveur ni port.
3. Page HTML + JavaScript (TP2) ou Streamlit (TP3) : laquelle choisiriez-vous pour une démonstration à un client ? Et pour l'application d'un technicien de maintenance ? Pourquoi ?
   Démonstration : Streamlit, rapide à construire, avec des graphiques. Application d'un technicien : une page web, plus légère, adaptable au téléphone et à l'interface personnalisable ; la clé ne devrait alors pas être saisie à la main, et il faudrait une vraie authentification.

## 6. Le rendu Git

- Lien de la pull request : …
- Le tag `tp3` existe sur GitHub : oui / non
- `git status` avant le commit : `.env`, `data/` ou `models/` apparaissaient-ils ? oui / non

## 7. Ce qui reste flou

…
