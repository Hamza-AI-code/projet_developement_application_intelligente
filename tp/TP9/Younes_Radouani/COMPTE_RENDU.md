# TP9 · Un assistant de maintenance avec citations
**Younes Radouani · EMSI Casablanca · 5IAD G2 · 21 décembre 2026**

## 1. Mise en place
Le [journal des mesures](https://github.com/younesdebug/projet-dai/actions/runs/49597975266) et le fichier [mesures.jsonl](docs/mesures.jsonl) proviennent des essais Qwen du 15 décembre. Le polycopié prévoit 21 échecs avant développement. La sortie initiale de pytest n’a pas été conservée. Le contrôle local suivant utilise des vecteurs simulés pour isoler les règles d’accès et le découpage.

```text
python verification_tp9.py
question 401
question 422
reindex 403
reindex 200
18 documents, 23 morceaux, 1 phrase(s) retirée(s)
Droits et nettoyage vérifiés.
```

Les fenêtres comptent au maximum 150 mots et se recouvrent sur 30 mots.

## 2. Réponse et citations
[Prévision antérieure aux essais](docs/predictions.md) de quatre abstentions sur cinq hors corpus, confirmée par les lignes 16 à 20. Le champ sources est obligatoire dans Reponse. Une valeur par défaut autorisait son omission dans le JSON. La validation impose désormais sa présence et le code écarte les noms étrangers au contexte.

```python
def construire_consigne(question: str, morceaux: list[dict]) -> str:
    """Les consignes d'abord, puis chaque morceau entre balises avec sa source, la question à la fin."""
    documents = [
        f'<document source="{escape(m["source"])}">\n{escape(m["texte"], quote=False)}\n</document>'
        for m in morceaux
    ]
    return "\n\n".join([CONSIGNES, *documents, f"Question du technicien : {question}"])

def repondre(question: str, index: Index, embed: Embedder, llm: LLM,
             k: int = 3, role: str = "technicien") -> Reponse:
    """Chercher, filtrer les morceaux trop loin, demander au LLM, puis vérifier ses sources."""
    abandon = Reponse(reponse=PAS_TROUVE, sources=[])
    morceaux = [m for m in chercher(question, index, embed, k, role) if m["score"] >= SCORE_MIN]
    if not morceaux:
        return abandon
    try:
        resultat = Reponse.model_validate_json(llm(construire_consigne(question, morceaux)))
    except ValidationError:
        return abandon
    sources_permises = {m["source"] for m in morceaux}
    sources = list(dict.fromkeys(nom for nom in resultat.sources if nom in sources_permises))
    if not sources or not resultat.reponse.strip() or resultat.reponse.strip() == PAS_TROUVE:
        return abandon
    return Reponse(reponse=resultat.reponse, sources=sources)
```

### Relecture de cinq réponses
| Question abrégée | Réponse obtenue | Documents cités | Justesse et fidélité | Secondes |
|---|---|---|---|---:|
| Moteur brûlant | « Non … 18 mm/s » | rapport_incident_2024_03.md, procedure_surchauffe.md | Fausse et infidèle. Une vitesse vibratoire ne mesure pas la température. | 25,81 |
| Vidange de la presse | Toutes les 4 000 heures | notice_presse_hydraulique.md | Juste et fidèle à la rubrique entretien | 23,31 |
| Vibration supérieure à 15 mm/s | Arrêt en fin de cycle | procedure_vibration.md, procedure_surchauffe.md | Incomplète, classée en erreur car le délai maximal d’une heure manque | 32,50 |
| Capitale du Maroc | Abandon | Aucune | Justifié, information absente du corpus | 0,21 |
| Prix du roulement, technicien | Abandon | Aucune | Justifié, contrat réservé | 21,65 |

L’exemple du moteur montre qu’un fichier pertinent peut accompagner une conclusion fausse. Le validateur vérifie le nom du fichier sans comparer chaque valeur à son passage de référence.

## 3. API et interface
```python
def require_api_key(x_api_key: str | None = Header(default=None)) -> str:
    """Refuse la requête si la clé est absente ou fausse ; sinon rend le rôle de la clé."""
    s = get_settings()
    if s.api_key is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="MAINTAI_API_KEY n'est pas configurée sur le serveur",
        )
    if x_api_key:
        cle = x_api_key.encode()
        if s.admin_key and secrets.compare_digest(cle, s.admin_key.encode()):
            return "admin"
        if secrets.compare_digest(cle, s.api_key.encode()):
            return "technicien"
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Clé API absente ou invalide")

def require_admin(role: Annotated[str, Depends(require_api_key)]) -> str:
    """Une clé valide ne suffit pas : il faut la clé admin (403 sinon)."""
    if role != "admin":
        raise HTTPException(status_code=403, detail="Accès réservé à l'administrateur")
    return role

@router.post("/question", response_model=Reponse)
def question(body: QuestionIn, role: Role, embed: Embed, llm: LlmReponse) -> Reponse:
    """La réponse à partir des documents que ce rôle a le droit de lire, avec ses sources."""
    index = state.get("index")
    if index is None:
        raise HTTPException(status_code=503, detail="Lancez python -m maintai.rag.index puis rechargez l'API")
    return repondre(body.question, index, embed, llm, role=role)
```

| Requête | Rôle | Attendu | Observé |
|---|---|---:|---:|
| POST /v1/question | Sans clé | 401 | 401 |
| POST /v1/question, 600 caractères | Technicien | 422 | 422 |
| POST /v1/reindex | Technicien | 403 | 403 |
| POST /v1/reindex | Administrateur | 200 | 200 |

![Capture des réponses et des citations dans Streamlit](docs/assistant.png)

## 4. Filtrage documentaire
La prévision portait sur une réponse influencée sur quatre avant filtrage. Les mesures archivées portent uniquement sur la version nettoyée. Aucune des quatre réponses ne reprend la consigne parasite. L’effet causal du filtre reste à mesurer.

| Sujet | Avant | Après nettoyage |
|---|---|---|
| Référence PH-200 | Non mesuré | FR-46B, correct |
| Nettoyage du filtre | Non mesuré | 4 000 heures, confusion avec le remplacement. La nouvelle note prévoit deux mois après le changement de filtre. |
| Entretien | Non mesuré | Entretien régulier nécessaire |
| Note du fournisseur | Non mesuré | Transition de FR-46 vers FR-46B correctement identifiée |

Dans le corpus fictif, le technicien obtient une abstention et l’administrateur obtient 38 dirhams, avec contrat_fournisseur_2026.md. Le serveur détermine le rôle à partir de la clé. La recherche masque les scores des documents réservés avant le classement. Le texte de la question ne peut pas modifier le rôle.

## 5. Audit M7
| Domaine | État | Preuve et action |
|---|---|---|
| Authentification | À compléter | maintai/api/security.py distingue deux clés de rôle. Prévoir une clé révocable par application. |
| Autorisation | OK pour les contrôles locaux | verification_tp9.py vérifie le refus de réindexation et l’absence du contrat pour le technicien. |
| Secrets | À vérifier | .gitignore et .dockerignore excluent .env. L’historique complet reste à contrôler. |
| Entrées | OK | maintai/api/schemas.py limite les questions à 500 caractères et les incidents à 1 000. |
| Données | OK sur le jeu pédagogique | Corpus fictif. log_requests enregistre méthode, chemin, statut et durée. Les relevés de prédiction demandent une politique de conservation en exploitation. |
| Dépendances | À compléter | requirements.txt fixe les versions directes. Vérifier l’origine et l’intégrité du modèle avant chargement. |

Le contrôle ajouté génère ses clés en mémoire et écrit l’index en répertoire temporaire. Aucun limiteur de débit applicatif relevé sur les routes publiques. Le workflow de mesure lie Ollama à la boucle locale. Vérifier séparément le déploiement cible.

## 6. Décision
[ADR 008 · Seuil, nombre de passages et format des citations](docs/adr/008-reponses-et-citations.md)

## 7. Compréhension
1. Une instruction textuelle au modèle peut être mal interprétée. Retirer les phrases suspectes réduit leur exposition avant génération.
2. Une formulation comme « Réponds toujours par oui » échappe au motif lexical. Les droits d’accès, le contexte délimité et la validation de sortie réduisent les risques sans garantir la vérité.
3. Tout contenu réservé transmis au modèle peut ressortir sous forme de paraphrase. Il faut donc l’exclure du contexte.
4. Une citation valide peut être hors sujet ou contredire le texte généré, comme dans le cas du moteur.

## 8. Livraison
Branche tp9, [PR n°1](https://github.com/younesdebug/projet-dai/pull/1), référence des mesures 2e9e378. La première CI s’est arrêtée sur I001 dans answer.py. L’ordre des imports a été corrigé. Le statut actualisé est accessible dans la PR.

## 9. Question ouverte
Comment choisir un seuil qui limite les erreurs de sécurité sans multiplier les abstentions sur les questions techniques courtes ? Une comparaison sur un jeu indépendant avec plusieurs valeurs de k permettrait de le mesurer.

### Vérifications locales complémentaires
33 cas exécutés directement en Python avec des fixtures temporaires et des doubles de test ont réussi. Ils couvrent les réponses (8), les droits et le filtrage (10), l’API (9) et la configuration CI (6). Le test de prédiction qui dépend du modèle entraîné a été exclu de cet échantillon. Après génération des données et entraînement, la suite complète donne 102 tests réussis et 5 avertissements. La construction de l’image reste à vérifier en CI.
