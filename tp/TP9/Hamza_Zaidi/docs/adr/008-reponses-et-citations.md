# ADR 008 : réponses et citations

Date : 27/12/2026 · Auteurs : Hamza Zaidi

## Contexte
L'assistant doit répondre à partir des documents de l'atelier, dire d'où vient la réponse, et ne pas inventer.

## Options étudiées
1. Seuil SCORE_MIN bas (0,35) : écarte seulement les questions sans rapport, la consigne fait le reste.
2. Seuil plus haut : moins de questions hors corpus envoyées au LLM, mais de bonnes questions peuvent être perdues.

## Décision
k = 3, SCORE_MIN = 0.35. La réponse est un JSON avec `reponse` et `sources` (noms des fichiers, obligatoires). Les sources non données au modèle sont retirées. Si rien ne passe le seuil, si le JSON est invalide ou si aucune source ne reste, l'assistant répond : « Je ne trouve pas la réponse dans les documents. »

Mesures sur 5 réponses jugées à la main : 3 justes, 0 fausses, 2 abandons. Meilleurs cosinus des 5 questions hors corpus : 0.617, 0.393, 0.200, 0.488, 0.342.

## Conséquences
Chaque réponse peut être vérifiée dans le document cité. Une citation ne prouve pas que la phrase est vraie : le technicien doit relire la source pour une action importante. L'échantillon est petit, il faudra remesurer.
