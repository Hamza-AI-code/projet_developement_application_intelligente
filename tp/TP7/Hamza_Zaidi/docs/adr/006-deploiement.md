# ADR 006 : déploiement de MaintAI

Date : 27/12/2026 · Auteurs : Hamza Zaidi

## Contexte
La version en service doit être une version testée, installable sur un PC sans Python ni code source. On doit pouvoir revenir à la précédente en une minute.

## Options étudiées
1. Copier le code sur le PC et construire sur place : simple, mais il faut le code et la version installée n'est pas forcément testée.
2. Publier l'image par la CI sur ghcr.io : image testée et versionnée, mais elle dépend de GitHub et du réseau.

## Décision
Option 2. Pour chaque tag `v*`, la CI publie l'image sur `ghcr.io`. Le modèle et les données de référence viennent de l'artefact `maintai-modele` du même run. Le PC de déploiement n'a que `compose.yaml`, `.env`, `models/` et `data/`. Retour arrière : remettre l'ancien tag dans `MAINTAI_IMAGE`, puis `docker compose up -d`.

## Conséquences
Le déploiement et le retour arrière se font en changeant une ligne. En contrepartie, le paquet est public, le modèle se copie à la main (il faut remettre celui du même run que l'image) et les artefacts expirent sur GitHub. Il faut surveiller `/health`, le journal et la dérive.
