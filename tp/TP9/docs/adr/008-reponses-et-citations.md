# ADR 008 : réponses et citations de l'assistant

Date : 15/12/2026 · Auteurs : Salma Chair (5IIR G2)

## Contexte
L'assistant répond aux techniciens à partir de 18 documents (23 morceaux de 150 mots). Une réponse inventée peut conduire à une mauvaise intervention. Il faut donc qu'elle s'appuie sur les documents, qu'elle dise d'où elle vient, et qu'elle se taise quand le corpus ne contient pas la réponse.

## Options étudiées
1. **Laisser le LLM répondre librement, sources facultatives** : réponses plus fluides, mais `qwen2.5:1.5b` ne remplit pas `sources` et invente sur les questions hors corpus.
2. **Réponse structurée, sources obligatoires et vérifiées, seuil de pertinence** : plus de « Je ne trouve pas », mais chaque réponse rendue est rattachée à un document réellement fourni.

## Décision
Option 2 :
- **k = 3** morceaux : assez pour couvrir une procédure découpée en deux morceaux, sans noyer un modèle de 1,5 milliard de paramètres. Le hit@3 du TP8 est meilleur que le hit@1.
- **SCORE_MIN = 0,35** (cosinus) : les questions hors sujet (capitale du Maroc, directeur de l'usine) tombent dessous et ne coûtent aucun appel au LLM. À réajuster avec les scores mesurés sur `rag_eval/hors_corpus.jsonl`.
- **Format des citations** : JSON `{"reponse": …, "sources": [noms de fichiers]}`, imposé par le schéma, `sources` obligatoire. On ne garde que les noms des documents réellement donnés au LLM, sans doublon.
- **Rien de pertinent** (aucun morceau ≥ SCORE_MIN, JSON invalide, ou aucune source vérifiable) : réponse exacte « Je ne trouve pas la réponse dans les documents. », sans source.

## Conséquences
- Plus de réponses inventées hors corpus, et chaque réponse est traçable jusqu'à un fichier.
- Plus de refus : une bonne réponse dont le modèle oublie la source est rejetée.
- Une source vérifiée ne garantit pas une réponse fidèle : relecture à la main d'un échantillon à chaque changement de modèle, de k ou de SCORE_MIN.
- À surveiller : la part de « Je ne trouve pas » sur les vraies questions (seuil trop haut) et les morceaux réservés (`<!-- acces: admin -->`), toujours filtrés avant la recherche.
