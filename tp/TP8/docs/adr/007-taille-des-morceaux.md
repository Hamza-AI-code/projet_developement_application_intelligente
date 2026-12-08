# ADR 007 : taille des morceaux de l'index de recherche

Date : 08/12/2026 · Auteurs : Salma Chair, …

## Contexte
MaintAI cherche dans 17 documents de l'atelier (notices, procédures, rapports, registre) le passage qui répond à la question d'un technicien ; en séance 11, ces passages seront donnés au LLM. Chaque document est découpé en morceaux de N mots avant le calcul des vecteurs (`qwen3-embedding:0.6b`, en local) : trop petits, ils perdent le contexte (de quelle machine parle-t-on ?) ; trop grands, ils noient la réponse dans du texte voisin et coûtent plus cher à relire pour le LLM. Mesure de référence : hit@1 et hit@3 sur les 15 questions de `rag_eval/questions.jsonl`.

## Options étudiées

| Option | Morceaux | Durée de l'index | hit@1 | hit@3 |
|---|---|---|---|---|
| 30 mots, chevauchement 8 | ⟨⟩ | ⟨⟩ s | ⟨⟩ | ⟨⟩ |
| 60 mots, chevauchement 15 | 55 | 7 s | ⟨⟩ | ⟨⟩ |
| 150 mots, chevauchement 30 | ⟨⟩ | ⟨⟩ s | ⟨⟩ | ⟨⟩ |

1. **30 mots** : passages courts et précis, faciles à citer ; mais un morceau du milieu d'une notice ne dit plus de quelle machine il parle (« 4 000 heures : vidange »), et une réponse peut être coupée entre deux morceaux.
2. **60 mots** : un paragraphe environ, assez de contexte pour situer la machine, assez court pour rester centré sur une idée.
3. **150 mots** : presque tout le document dans un morceau ; le bon document remonte facilement, mais le passage est long, son vecteur mélange plusieurs sujets, et le LLM devra lire 3 × 150 mots par question.

## Décision
⟨À finaliser avec les mesures⟩ Nous retenons **⟨taille⟩ mots, chevauchement ⟨⟩**, parce que ⟨meilleur hit@3 / meilleur compromis hit@1–hit@3⟩ sur nos 15 questions, avec des passages assez courts pour être donnés au LLM en séance 11.

## Conséquences
- Facilite : des passages courts à citer au technicien et à mettre dans la consigne du LLM ; l'index se reconstruit en quelques secondes (`python -m maintai.rag.index --taille … --chevauchement …`).
- Rend plus difficile : les réponses qui s'étalent sur plusieurs paragraphes peuvent être coupées.
- À surveiller : hit@k à chaque ajout de documents ou de questions de test ; l'ajout du titre du document dans chaque morceau (`--titre`, exercice 5 de la séance 10) ; le changement de modèle d'embedding, qui oblige à reconstruire l'index et à refaire cette mesure.
