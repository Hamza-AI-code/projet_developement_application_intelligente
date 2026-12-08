# ADR 007 : taille des morceaux de l'index de recherche

Date : 08/12/2026 · Auteurs : Salma Chair, …

## Contexte
MaintAI cherche dans 17 documents de l'atelier (notices, procédures, rapports, registre) le passage qui répond à la question d'un technicien ; en séance 11, ces passages seront donnés au LLM. Chaque document est découpé en morceaux de N mots avant le calcul des vecteurs (`qwen3-embedding:0.6b`, en local) : trop petits, ils perdent le contexte (de quelle machine parle-t-on ?) ; trop grands, ils noient la réponse dans du texte voisin et coûtent plus cher à relire pour le LLM. Mesure de référence : hit@1 et hit@3 sur les 15 questions de `rag_eval/questions.jsonl`.

## Options étudiées

| Option | Morceaux | Durée de l'index | hit@1 | hit@3 |
|---|---|---|---|---|
| 30 mots, chevauchement 8 | 111 | 6 s | 0,53 | 0,73 |
| 60 mots, chevauchement 15 | 55 | 5 s | 0,53 | 0,87 |
| 150 mots, chevauchement 30 | 22 | 4 s | **0,67** | **0,87** |

1. **30 mots** : passages courts et précis, faciles à citer ; mais un morceau du milieu d'une notice ne dit plus de quelle machine il parle (« 4 000 heures : vidange »), et une réponse peut être coupée entre deux morceaux.
2. **60 mots** : un paragraphe environ, assez de contexte pour situer la machine, assez court pour rester centré sur une idée.
3. **150 mots** : presque tout le document dans un morceau ; le bon document remonte facilement, mais le passage est long, son vecteur mélange plusieurs sujets, et le LLM devra lire 3 × 150 mots par question.

## Décision
Nous retenons **150 mots, chevauchement 30** : c'est la meilleure option sur nos deux mesures (hit@1 = 0,67 contre 0,53 ; hit@3 = 0,87, à égalité avec 60 mots), pour un coût d'index négligeable (4 s). La raison principale : sur nos documents, un morceau de 150 mots contient presque toujours le titre de la notice, donc la machine dont il parle ; en 30 et 60 mots, des passages comme « Toutes les 4 000 heures : vidange » perdent ce contexte et ne sont plus retrouvés (question sur la vidange de la presse hydraulique, ratée en 30 et 60, trouvée en 150).

## Conséquences
- Facilite : le bon document remonte mieux, même pour une question qui ne reprend pas les mots du passage ; l'index se reconstruit en quelques secondes (`python -m maintai.rag.index --taille 150 --chevauchement 30`).
- Rend plus difficile : le LLM recevra en séance 11 environ 3 × 150 = 450 mots par question (consigne plus longue, réponse plus lente) ; un morceau mélange plusieurs sujets, donc la citation donnée au technicien est moins précise ; 22 morceaux pour 17 documents, c'est presque « un document = un morceau », ce qui ne tiendra pas avec un corpus plus gros.
- Mesures restantes : 2 questions toujours ratées à 150 (« chiffons pleins d'huile » dans `manuel_atelier.md`, « courroie du compresseur C1 » dans `registre_maintenance_2025.md`) : deux documents longs et variés où 150 mots mélangent trop de sujets.
- À surveiller : hit@k à chaque ajout de documents ou de questions de test ; l'ajout du titre du document dans chaque morceau (`--titre`, exercice 5 de la séance 10) ; le changement de modèle d'embedding, qui oblige à reconstruire l'index et à refaire cette mesure.
