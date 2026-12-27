# Compte rendu · TP2 : tester, sécuriser et appeler l'API MaintAI

**Groupe :** G2 CFC  ·  **Membres :** Hamza Zaidi  ·  **Date :** 03/11/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP2.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).

---

## 1. Activité 1 : casser son API (dans `TP/TP1`)

Vos cinq requêtes, le code que vous aviez **prévu**, puis le code **obtenu** dans `/docs` :

| Requête | Ce qui ne va pas | Code prévu | Code obtenu |
|---|---|---|---|
| 1 | champ manquant | | |
| 2 | valeur absurde | | |
| 3 | texte au lieu d'un nombre | | |
| 4 | champ en trop | | |
| 5 | mauvaise route | | |

Une de vos prévisions était-elle fausse ? Laquelle, et pourquoi ?

…

Dernière ligne de `python -m pytest` avec `tests/test_casser.py` (dans `TP/TP1`) :

```
(collez ici)
```

À quoi sert `@pytest.mark.parametrize` ? Combien de tests pytest compte-t-il pour votre fonction, et pourquoi ?

…

## 2. ruff

Sortie de `ruff check .` dans `TP/TP1` :

```
(collez ici)
```

Quelle différence entre `ruff check .` et `python -m pytest` ? Que vérifie chacun ?

…

## 3. Mise en place du TP2 (dans `TP/TP2`)

Dernière ligne de `python -m pytest` juste après la mise en place :

```
2 failed, 16 passed in 1.28s
```

Quels sont les deux tests qui échouent, et que reçoivent-ils au lieu de 401 ?

`test_missing_key_is_rejected` et `test_wrong_key_is_rejected`. Ils reçoivent **200** : l'API répond sans vérifier la clé.

## 4. La clé API (sprint 1)

Votre fonction `require_api_key()` (`maintai/api/security.py`) :

```python
def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Refuse la requête si la clé est absente ou fausse."""
    expected = get_settings().api_key
    if expected is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="La clé API n'est pas configurée sur le serveur",
        )
    # compare_digest sur des octets : accepte aussi les caractères non ASCII
    if x_api_key is None or not secrets.compare_digest(
        x_api_key.encode(), expected.encode()
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé API absente ou invalide",
        )
```

Votre ligne `router = ...` dans `maintai/api/main.py` :

```python
router = APIRouter(prefix="/v1", dependencies=[Depends(require_api_key)])
```

Après avoir écrit `security.py` seul (sans toucher au router), combien de tests échouent ? Pourquoi ?

Toujours **2**. La fonction existe, mais aucune route ne l'appelle.

Dernière ligne de `python -m pytest` à la fin du sprint 1 :

```
18 passed in 1.01s
```

Serveur lancé avec `uvicorn maintai.api.main:app --env-file .env` :

| Requête | Code obtenu | Réponse (le corps JSON) |
|---|---|---|
| `GET /health`, sans clé | 200 | `{"status":"ok","model_loaded":true}` |
| `POST /v1/predict`, relevé normal, sans clé | 401 | `{"detail":"Clé API absente ou invalide"}` |
| `POST /v1/predict`, relevé normal, fausse clé | 401 | `{"detail":"Clé API absente ou invalide"}` |
| `POST /v1/predict`, relevé normal, bonne clé | 200 | `{"failure_probability":0.0027,"alert":false,"threshold":0.3,"model_version":"2026-12-27T20:19:32Z"}` |
| `POST /v1/predict`, 500 °C, sans clé | 401 | `{"detail":"Clé API absente ou invalide"}` |
| `POST /v1/predict`, 500 °C, bonne clé | 422 | `{"detail":[{"type":"less_than_equal","loc":["body","temperature_c"],"msg":"Input should be less than or equal to 150","input":500,"ctx":{"le":150.0}}]}` |

500 °C sans clé et 500 °C avec la clé ne donnent pas le même code. Pourquoi ?

La clé est vérifiée avant les données. Sans clé, la requête est arrêtée (401) sans que les valeurs soient examinées ; avec la clé, la validation s'applique (422).

Relancez uvicorn **sans** `--env-file .env` et envoyez un relevé avec votre clé. Quel code obtenez-vous, et pourquoi ce n'est pas 401 ?

**500** : `{"detail":"La clé API n'est pas configurée sur le serveur"}`. C'est une erreur de configuration du serveur et non du client : le serveur n'a aucune clé à laquelle comparer.

## 5. La page web (sprint 2)

Votre code `fetch` (le contenu du `addEventListener` dans `web/index.html`) :

```javascript
document.getElementById("go").addEventListener("click", async () => {
  const reading = Object.fromEntries(FEATURES.map(f => [f, Number(document.getElementById(f).value)]));
  const adresse = document.getElementById("url").value.replace(/\/+$/, "") + "/v1/predict";
  const cle = document.getElementById("key").value;
  show("", "Envoi...");
  try {
    const resp = await fetch(adresse, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": cle },
      body: JSON.stringify(reading),
    });
    const data = await resp.json();
    if (!resp.ok) {
      const detail = Array.isArray(data.detail)
        ? data.detail.map(d => `${d.loc.at(-1)} : ${d.msg}`).join(" ; ")
        : data.detail;
      show("err", `Erreur ${resp.status} : ${detail}`);
      return;
    }
    const pct = (data.failure_probability * 100).toFixed(1);
    show(data.alert ? "alert" : "ok",
      `Probabilité de panne : ${pct} % (${data.alert ? "ALERTE" : "pas d'alerte"})`);
  } catch (e) {
    show("err", `API injoignable (arrêtée, ou bloquée par CORS) : ${e.message}`);
  }
});
```

Ce qu'affiche la page (servie sur le port 5500) :

| Essai | Ce qu'affiche la page |
|---|---|
| relevé normal, bonne clé | Probabilité de panne : 0.3 % (pas d'alerte) |
| 500 °C, bonne clé | Erreur 422 : temperature_c : Input should be less than or equal to 150 |
| relevé normal, fausse clé | Erreur 401 : Clé API absente ou invalide |

**Expérience CORS.** Servez la page sur le port 5501. Que dit la page, et que dit la console (F12) ?

Page : « API injoignable (arrêtée, ou bloquée par CORS) : Failed to fetch ».

Console :

```
Access to fetch at 'http://localhost:8000/v1/predict' from origin 'http://localhost:5501' has been blocked by CORS policy: Response to preflight request doesn't pass access control check: No 'Access-Control-Allow-Origin' header is present on the requested resource.
```

La requête `OPTIONS` reçoit `400 Disallowed CORS origin` et le `POST` n'est pas envoyé.

Pourquoi `curl.exe` obtient-il une réponse alors que la page du port 5501 est bloquée ?

CORS est une règle appliquée par le navigateur. `curl` ne l'applique pas : avec la bonne clé, il obtient 200, même en envoyant `Origin: http://localhost:5501`. CORS ne remplace donc pas la clé API.

## 6. Les tests de l'activité 1 dans le TP2

Copiez `test_casser.py` dans `TP/TP2/tests`. Sans `headers=HEADERS`, combien de tests échouent, et avec quel code ? Lequel des cinq cas passe quand même, et pourquoi ?

…

Dernière ligne de `python -m pytest` avec `headers=HEADERS` :

```
(collez ici)
```

## 7. Questions de compréhension

1. Quelle différence entre 401 et 422 ? Et entre 401 et 403 ?
   401 : le client n'est pas authentifié (clé absente ou fausse). 422 : la requête est lue mais les données sont invalides. 403 : le client est identifié mais n'a pas le droit de faire l'action.
2. Pourquoi la clé n'est-elle ni dans le code ni dans Git ? Que contiennent `.env` et `.env.example`, et lequel est commité ?
   Une clé commitée reste dans l'historique Git et peut être lue. `.env` contient la vraie clé et les origines autorisées (ignoré par Git) ; `.env.example` contient des valeurs factices et il est commité.
3. Pourquoi la clé voyage-t-elle dans un en-tête et pas dans l'URL ?
   Les URL sont enregistrées dans les journaux du serveur, l'historique du navigateur et les proxys. En production, il faut aussi HTTPS pour chiffrer l'en-tête.
4. Que fait `secrets.compare_digest` de plus qu'un simple `==` ?
   Sa durée ne dépend pas de la position du premier caractère faux, ce qui empêche de deviner la clé en mesurant le temps de réponse.
5. Qu'est-ce qu'une « origine » ? `http://localhost:5500` et `http://localhost:8000` sont-elles la même origine ?
   Le triplet schéma + domaine + port. Non : les ports diffèrent.

## 8. Le rendu Git

- Lien de la pull request : …
- Le tag `tp2` existe sur GitHub : oui / non
- `git status` avant le commit : le fichier `.env` apparaissait-il ? oui / non
- Qui a relu la pull request, et quel commentaire a-t-il laissé ?
  …

## 9. Ce qui reste flou

…
