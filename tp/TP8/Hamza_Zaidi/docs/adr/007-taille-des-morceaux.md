# ADR 007 : taille des morceaux

Date : 27/12/2026 · Auteurs : Hamza Zaidi

## Contexte
La recherche doit retrouver la bonne procédure dans les documents de l'atelier. La taille des morceaux change les résultats et la quantité de texte que le LLM lira en séance 11.

## Options étudiées
1. 60 mots (chevauchement 15) : 55 morceaux, index en 53 s, hit@1 0.53, hit@3 0.87.
2. 30 mots (chevauchement 10) : 118 morceaux, index en 63 s, hit@1 0.53, hit@3 0.80.
3. 150 mots (chevauchement 30) : 22 morceaux, index en 44 s, hit@1 0.67, hit@3 0.87.

## Décision
Morceaux de 150 mots avec un chevauchement de 30 : hit@1 0.67, hit@3 0.87.

## Conséquences
En séance 11, le LLM lira les 3 morceaux trouvés, soit jusqu'à 450 mots. Des morceaux plus grands coûtent du temps de réponse, des morceaux plus petits peuvent couper une idée. Il faudra remesurer si les documents changent.
