# ADR 006 · Distribuer une version de MaintAI

**Younes Radouani · 5IA G2 · 1er décembre 2026 · Décision retenue pour le TP**

## Contexte
Le poste cible dispose de Docker Compose. Une version doit pouvoir être identifiée, reproduite et restaurée sans entraîner un modèle sur ce poste.

## Options étudiées
1. Copier le code et entraîner sur chaque poste. L'installation prend du temps, le résultat dépend du poste et la version servie devient difficile à identifier.
2. Associer une image à un modèle produit par le même run. Les deux composants se transportent séparément et le poste cible exécute un Compose court.

## Décision
Le job test entraîne le modèle et conserve `models/` et `data/sensors.csv` dans l'artefact `maintai-modele`. Le job image attend le succès des tests et, en 0.5.2, démarre le conteneur avec cet artefact pour vérifier la santé et une prédiction. Une référence Git `v*` autorise ensuite la publication sur GHCR. Le déploiement reste manuel.

## Mise en service
Conserver par version le tag, l'identifiant du run, le digest de l'image et son artefact. Dans le répertoire de déploiement, placer `compose.yaml`, un `.env` local, puis les répertoires `models/` et `data/` du même run. Renseigner `MAINTAI_IMAGE` et la clé dans `.env`. Exécuter `docker compose pull` puis `docker compose up -d`. Vérifier `docker compose ps`, le chargement du modèle sur `/health`, la version OpenAPI et une prédiction authentifiée depuis un autre poste.

## Retour arrière
Conserver la version précédente et son modèle. Restaurer la paire image/artefact précédente, replacer son tag dans `.env` et relancer Compose. Si les modèles diffèrent, arrêter l'API pendant l'échange des montages ou préparer les deux jeux dans des répertoires de version. Conserver les journaux hors des répertoires remplacés. Mesurer le délai jusqu'à la première réponse saine.

## Coût et limites
Ce choix demande du stockage pour les images, des copies durables des artefacts et une vérification manuelle de leur correspondance. Un poste unique peut subir une coupure au redémarrage. Le registre, le pare-feu et le réseau du site doivent être testés séparément. Les mesures locales du TP figurent dans le compte rendu.
