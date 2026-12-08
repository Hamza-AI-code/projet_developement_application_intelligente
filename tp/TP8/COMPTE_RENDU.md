# Compte rendu · TP8, partie 1 : un LLM dans MaintAI, et la recherche par le sens

**Groupe :** G2  ·  **Membres :** Salma Chair, …  ·  **Date :** 08/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP8.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).
> Quand une partie demande une **prédiction**, écrivez-la **avant** d'exécuter, et ne la corrigez pas ensuite.

---

## 1. Mise en place (dans `TP/TP8`)

Sortie de `ollama list` (les deux modèles) :

```
⟨MESURE : bloc « ollama list » de sorties_cr.txt⟩
```

Dernière ligne de `python -m pytest` avant d'écrire le moindre code :

```
FAILED tests/test_llm.py::test_une_reponse_valide_donne_un_incident - NotImplementedError: extraire_incident : à écrire au sprint 1
1 failed, 27 passed, 4 warnings in 9.12s
```

## 2. Sprint 1 : du message du technicien à un incident vérifié

**Prédiction.** Sur les 5 messages de `messages.txt`, combien de réponses du LLM seront valides **sans** le schéma imposé ? Et avec ?

Sans : ⟨TA PRÉDICTION⟩  ·  Avec : ⟨TA PRÉDICTION⟩

**Mesuré** : sans schéma **0/5** (JSON entouré de ```json, clés en anglais `symptom` / `urgency`, symptômes recopiés du message) ; avec le schéma **5/5** valides (voir `EXERCICES.md`, exercices 1 et 2).

Votre classe `Incident` et votre fonction `extraire_incident` (version finale, après l'exercice 4 de la séance 10 : `symptomes` est devenu une liste) :

```python
class Incident(BaseModel):
    """Le formulaire que le LLM doit remplir."""

    machine: str
    # Exercice 4 : une liste au lieu d'une seule case (« chauffe ET vibre »), de 1 à 3 symptômes
    symptomes: list[Literal["surchauffe", "vibration", "bruit", "fuite", "arret", "autre"]] = Field(
        min_length=1, max_length=3
    )
    urgence: int = Field(ge=1, le=3)
    temperature_c: float | None = Field(default=None, ge=-20, le=150)


def extraire_incident(message: str, llm: LLM) -> Incident:
    """Demande au LLM de remplir le formulaire ; vérifie ; renvoie l'erreur une fois ; abandonne."""
    consigne = (
        "Extrais l'incident de ce message de technicien. Réponds uniquement en JSON "
        f"avec les champs machine, symptomes (liste), urgence (1 à 3), temperature_c.\n\n{message}"
    )
    for _ in range(2):                          # au plus deux essais
        brut = llm(consigne)
        try:
            return Incident.model_validate_json(brut)   # lit ET vérifie le JSON
        except ValidationError as erreur:
            consigne += (
                f"\n\nRéponse invalide :\n{brut}\n"
                f"Erreurs : {erreur}\nCorrige et réponds uniquement en JSON valide."
            )
    raise ValueError("Le LLM n'a pas produit de JSON valide")
```

Sortie de `python -m maintai.llm "..."` pour deux messages, et le temps de réponse :

```
⟨MESURE : bloc « Extraction » de sorties_cr.txt⟩
```

Un incident **valide mais faux** que vous avez obtenu : le message, la réponse, et ce qui est faux.

Message : « fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine »
Réponse : `{"machine": "T1", "symptome": "fuite", "urgence": 2, "temperature_c": null}`
Faux : la machine a perdu son type (« T1 » au lieu de « tour T1 »), et l'urgence vaut 2 alors que la flaque **grandit** (on attendait 3). Pydantic accepte tout : chaque valeur respecte les règles du formulaire. Le schéma garantit la **validité**, pas la **justesse**.

## 3. Sprint 2 : chercher par le sens

**Prédiction.** Avec des morceaux de 30 mots, puis de 150 mots : lequel aura le meilleur hit@3 ? le meilleur hit@1 ? Pourquoi ?

⟨TA PRÉDICTION⟩

Vos fonctions `decouper` et `chercher` :

```python
def decouper(texte: str, taille: int = 60, chevauchement: int = 15) -> list[str]:
    """Des morceaux de `taille` mots ; deux morceaux voisins partagent `chevauchement` mots."""
    if not 0 <= chevauchement < taille:
        raise ValueError("Il faut 0 <= chevauchement < taille")
    mots = texte.split()
    if len(mots) <= taille:                     # texte court : un seul morceau
        return [" ".join(mots)]
    pas = taille - chevauchement                # 60 - 15 : on avance de 45 mots
    morceaux = []
    for debut in range(0, len(mots), pas):
        morceaux.append(" ".join(mots[debut:debut + taille]))
        if debut + taille >= len(mots):         # ce morceau atteint la fin : aucun mot perdu, on s'arrête
            break
    return morceaux


def chercher(question: str, index: Index, embed: Embedder, k: int = 3) -> list[dict]:
    """Les k morceaux les plus proches de la question, du plus proche au moins proche."""
    q = normaliser(embed([question]))[0]                 # 1. vecteur de la question, longueur 1
    scores = index.vecteurs @ q                          # 2. un cosinus par morceau, en une opération
    meilleurs = np.argsort(scores)[::-1][:k]             # 3. les k plus grands, du plus grand au plus petit
    return [                                             # 4. source, texte et score arrondi
        {
            "source": index.morceaux[i]["source"],
            "texte": index.morceaux[i]["texte"],
            "score": round(float(scores[i]), 3),
        }
        for i in meilleurs
    ]
```

Sorties de `python -m maintai.rag.index` et `python -m maintai.rag.evaluate` (et `-k 1`) pour vos deux tailles :

```
⟨MESURE : blocs « Index : 30 mots » et « Index : 150 mots » de sorties_cr.txt⟩
```

| Taille, chevauchement | Morceaux | Durée de l'index (s) | hit@1 | hit@3 |
|---|---|---|---|---|
| 30, 8 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 150, 30 | ⟨⟩ | ⟨⟩ | ⟨⟩ | ⟨⟩ |
| 60, 15 (référence) | 55 | 7 | ⟨⟩ | ⟨⟩ |

Une question ratée : quel morceau la recherche a-t-elle rendu à la place, et pourquoi selon vous ?

⟨À REMPLIR avec une question « ratée » de sorties_cr.txt⟩

## 4. Décision : l'ADR 007 « taille des morceaux »

Voir `docs/adr/007-taille-des-morceaux.md`, rempli avec nos mesures.

## 5. Questions de compréhension

1. **Pourquoi `extraire_incident` reçoit-elle le LLM en paramètre ? Que se passerait-il dans la CI de GitHub sinon ?**
   Pour pouvoir lui passer un **faux LLM** dans les tests (injection de dépendance) : une fonction Python qui rend une réponse écrite à l'avance. Les tests sont alors rapides, reproductibles et ne demandent ni réseau ni modèle. Sans ça, `extraire_incident` appellerait toujours Ollama : dans la CI de GitHub il n'y a pas de serveur Ollama ni de modèle téléchargé, les tests échoueraient tous (connexion refusée sur `localhost:11434`), et même avec un modèle ils seraient lents et dépendraient de ses réponses.

2. **Votre test `test_une_reponse_invalide_est_renvoyee_une_fois_avec_l_erreur` passe. Prouve-t-il que le vrai modèle corrige ses erreurs ?**
   Non. Le faux LLM a été **programmé** pour rendre une réponse invalide puis une réponse valide. Le test prouve que **notre code** renvoie l'erreur une fois et accepte la seconde réponse ; il ne dit rien de ce que fera le vrai modèle avec ce message d'erreur. Ça, il faut le mesurer avec le vrai modèle (exercice 2 : sans schéma, `qwen2.5:1.5b` reste invalide 5 fois sur 5).

3. **Pourquoi faut-il le même modèle d'embedding pour l'index et pour les questions ?**
   Chaque modèle place les textes dans **son propre espace** : la dimension (1024 nombres pour `qwen3-embedding:0.6b`) et le sens de chaque coordonnée lui sont propres. Comparer le vecteur d'une question calculé par un modèle avec ceux des morceaux calculés par un autre n'a pas de sens : au mieux le produit scalaire plante (dimensions différentes), au pire il donne des scores qui ne mesurent plus rien. Changer de modèle d'embedding oblige à **reconstruire l'index**.

4. **Un score de 0,40 entre une question et un morceau : est-ce une bonne correspondance ?**
   On ne peut pas le dire dans l'absolu : un cosinus n'a pas d'échelle universelle, il dépend du modèle. Avec `qwen3-embedding:0.6b`, nos bonnes réponses sortent autour de 0,58 à 0,67 (« Que faire si la vibration dépasse 15 mm/s ? » : 0,670, 0,637, 0,582, tous dans `procedure_vibration.md`) : 0,40 serait donc une correspondance faible. Ce qui compte, c'est le **rang** par rapport aux autres morceaux et un seuil **calibré** sur le jeu de questions de test, pas la valeur seule.

## 6. Le rendu Git

Branche, commits, lien de la pull request, état de la CI (verte ?) :

Branche `exos` · commits :
⟨coller la sortie de git log --oneline⟩
Pull request : ⟨lien⟩ · CI : ⟨verte / rouge⟩

## 7. Ce qui reste flou

⟨À écrire toi-même : une ou deux choses que tu n'as pas encore bien comprises.⟩
