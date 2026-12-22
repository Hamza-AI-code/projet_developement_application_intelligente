# ADR 008 · Réponses et citations
21 décembre 2026 · Younes Radouani · 5IAD G2

## Contexte
L’assistant répond à partir des notices de maintenance accessibles au rôle connecté. L’expérience du 15 décembre porte sur 15 questions du corpus, 5 hors corpus, 4 questions après nettoyage et 1 vérification administrateur. Les sorties sont conservées dans [mesures.jsonl](../mesures.jsonl).

## Options étudiées
Une seule source réduit le contexte, mais empêche de rapprocher une note fournisseur d’une notice. Trois extraits permettent ce rapprochement et peuvent aussi mélanger des unités ou des procédures. Un seuil plus élevé éliminerait certaines erreurs, au prix de réponses utiles.

## Décision
Conserver provisoirement k = 3 et SCORE_MIN = 0,35. Les cinq meilleurs scores hors corpus sont 0,616, 0,397, 0,199, 0,492 et 0,344. Deux questions sont écartées par le seuil et deux autres conduisent aussi à un abandon. La réponse sur la batterie (0,492) confond autonomie et recharge. Avec un seuil de 0,50 cette réponse aurait été écartée, ainsi que des documents pertinents, par exemple sur les graisses (0,415). Cette comparaison de scores ne constitue pas un second essai du modèle.

Le JSON exige reponse et sources. Les noms de fichiers sont dédupliqués et limités aux extraits autorisés retenus. Une recherche vide, un JSON invalide ou l’absence de citation valide conduisent à « Je ne trouve pas la réponse dans les documents. » avec une liste vide.

## Conséquences
Sur les cinq exemples relus dans le compte rendu, une réponse est correcte et complète, deux sont erronées et deux sont des abstentions appropriées. Sur les quinze questions internes, deux réponses sont des abstentions. Une citation valide établit la provenance du contexte. La fidélité de chaque affirmation exige une vérification supplémentaire, notamment sur les seuils et les unités. Avant utilisation sur le terrain, réserver les décisions de sécurité à une personne qualifiée.
