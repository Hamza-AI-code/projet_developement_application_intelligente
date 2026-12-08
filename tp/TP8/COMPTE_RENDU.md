# Compte rendu · TP8, partie 1 : un LLM dans MaintAI, et la recherche par le sens

**Groupe :** G2  ·  **Membres :** Salma Chair, …  ·  **Date :** 08/12/2026

> Remplissez chaque partie dans ce fichier, puis rendez-le avec la pull request du TP8.
> Collez les sorties du terminal entre les lignes ``` (trois accents graves).
> Quand une partie demande une **prédiction**, écrivez-la **avant** d'exécuter, et ne la corrigez pas ensuite.

---

## 1. Mise en place (dans `TP/TP8`)

Sortie de `ollama list` (les deux modèles) :

```
NAME                    ID              SIZE      MODIFIED       
qwen2.5:1.5b            65ec06548149    986 MB    35 minutes ago    
qwen3-embedding:0.6b    ac6da0dfba84    639 MB    57 minutes ago    
qwen2.5vl:7b            5ced39dfa4ba    6.0 GB    5 weeks ago       
qwen2.5:7b              845dbda0ea48    4.7 GB    5 weeks ago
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
> la presse 3 chauffe, 85 °C, et vibre fort depuis ce matin
{"machine": "la presse 3", "symptomes": ["vibration", "fuite", "fuite"], "urgence": 3, "temperature_c": 85.0}
real 1.88
> fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine
{"machine": "T1", "symptomes": ["fuite", "fuite", "fuite"], "urgence": 2, "temperature_c": null}
real 1.33

(real = temps total de la commande, en secondes, modèle déjà chargé)
```

Un incident **valide mais faux** que vous avez obtenu : le message, la réponse, et ce qui est faux.

Message : « fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine »
Réponse : `{"machine": "T1", "symptome": "fuite", "urgence": 2, "temperature_c": null}`
Faux : la machine a perdu son type (« T1 » au lieu de « tour T1 »), et l'urgence vaut 2 alors que la flaque **grandit** (on attendait 3). Pydantic accepte tout : chaque valeur respecte les règles du formulaire. Le schéma garantit la **validité**, pas la **justesse**.

Encore plus net avec la liste de symptômes (exercice 4) : « la presse 3 chauffe, 85 °C, et vibre fort » donne `"symptomes": ["vibration", "fuite", "fuite"]`. La surchauffe manque, une **fuite inventée** apparaît, et deux fois. Valide (1 à 3 valeurs de la liste), mais faux ; il faudrait au moins interdire les doublons (`uniqueItems`) et revoir la consigne.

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
===== Index : 30 mots, chevauchement 8 =====
111 morceaux de 30 mots (chevauchement 8), vecteurs de 1024 nombres, 6 s -> /Users/salma/Downloads/maintai-starter-tp8/index
hit@3 = 0.73 (11/15 questions)
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Tous les combien faut-il vidanger l'huile de la presse hydraulique ?
  ratée : Pourquoi la presse 3 est-elle tombée en panne en 2024 ?
  ratée : Quelle pression doit-on avoir aux prises d'air de l'atelier ?
hit@1 = 0.53 (8/15 questions)
  ratée : Que faire si la vibration dépasse 15 mm/s ?
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Tous les combien faut-il vidanger l'huile de la presse hydraulique ?
  ratée : Il y a une flaque d'huile sous le tour, que faire ?
  ratée : Quelles sont les étapes pour mettre une machine en sécurité avant de la réparer ?
  ratée : Pourquoi la presse 3 est-elle tombée en panne en 2024 ?
  ratée : Quelle pression doit-on avoir aux prises d'air de l'atelier ?

===== Index : 150 mots, chevauchement 30 =====
22 morceaux de 150 mots (chevauchement 30), vecteurs de 1024 nombres, 4 s -> /Users/salma/Downloads/maintai-starter-tp8/index
hit@3 = 0.87 (13/15 questions)
  ratée : Où faut-il jeter les chiffons pleins d'huile ?
  ratée : Quand a-t-on changé la courroie du compresseur C1 ?
hit@1 = 0.67 (10/15 questions)
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Le compresseur fait un bruit de métal quand il démarre, d'où ça vient ?
  ratée : Que se passe-t-il si la pompe tourne sans eau ?
  ratée : Où faut-il jeter les chiffons pleins d'huile ?
  ratée : Quand a-t-on changé la courroie du compresseur C1 ?

===== Index : 60 mots, chevauchement 15 =====
55 morceaux de 60 mots (chevauchement 15), vecteurs de 1024 nombres, 5 s -> /Users/salma/Downloads/maintai-starter-tp8/index
hit@3 = 0.87 (13/15 questions)
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Tous les combien faut-il vidanger l'huile de la presse hydraulique ?
hit@1 = 0.53 (8/15 questions)
  ratée : Que faire si la vibration dépasse 15 mm/s ?
  ratée : Le moteur de la presse est brûlant, faut-il l'arrêter ?
  ratée : Tous les combien faut-il vidanger l'huile de la presse hydraulique ?
  ratée : Le compresseur fait un bruit de métal quand il démarre, d'où ça vient ?
  ratée : La bande transporteuse ne bouge plus, que vérifier en premier ?
  ratée : Il y a une flaque d'huile sous le tour, que faire ?
  ratée : Quelles sont les étapes pour mettre une machine en sécurité avant de la réparer ?
```

| Taille, chevauchement | Morceaux | Durée de l'index (s) | hit@1 | hit@3 |
|---|---|---|---|---|
| 30, 8 | 111 | 6 | 0,53 (8/15) | 0,73 (11/15) |
| 150, 30 | 22 | 4 | **0,67** (10/15) | **0,87** (13/15) |
| 60, 15 | 55 | 5 | 0,53 (8/15) | **0,87** (13/15) |

Une question ratée : quel morceau la recherche a-t-elle rendu à la place, et pourquoi selon vous ?

« **Tous les combien faut-il vidanger l'huile de la presse hydraulique ?** » est ratée en 30 et en 60 mots, trouvée en 150.
La réponse est dans `notice_presse_hydraulique.md`, mais en 60 mots le morceau qui la contient commence au milieu de la liste d'entretien : « niveau d'huile au voyant. - Chaque mois : nettoyage du filtre de retour […] - Toutes les 4 000 heures : vidange complète de l'huile […] ». Il ne contient ni « presse » ni « hydraulique » : le découpage a coupé le titre (« Notice : presse hydraulique PH-200 ») du morceau. Pour la recherche, ce passage d'entretien ressemble à ceux des autres notices (pompe, compresseur, tour), qui remontent à sa place. En 150 mots, le morceau commence par le titre : la machine est nommée, il est trouvé. C'est l'idée de l'exercice 5 (le titre dans chaque morceau).
Autre ratée instructive : « Le moteur de la presse est **brûlant**, faut-il l'arrêter ? » (ratée en 30 et 60, et en hit@1 à 150). `procedure_surchauffe.md` parle de « température excessive » et de « 85 °C », jamais de « brûlant » ni de « presse » : le sens doit faire tout le travail, et un petit modèle d'embedding n'y suffit pas toujours.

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

Dépôt du groupe : `Hamza-AI-code/projet_developement_application_intelligente`, dossier `tp/TP8`, branche `tp8`.
Travail local sur la branche `exos` : commits « Sprint 1 : Incident + extraire_incident », « Sprint 2 : decouper + chercher », puis exercices de la séance 10.
Pull request : ⟨lien⟩ · CI : ⟨verte / rouge⟩

## 7. Ce qui reste flou

⟨À écrire toi-même : une ou deux choses que tu n'as pas encore bien comprises.⟩
