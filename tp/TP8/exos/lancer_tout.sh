#!/bin/zsh
# Lance les mesures des exercices 3 à 7 et garde chaque sortie dans sorties_exN.txt.
# Depuis la racine du projet, venv activé, Ollama lancé :  zsh exos/lancer_tout.sh
set -e
for n in 3 4 5 6 7; do
  echo "\n########## Exercice $n ##########"
  python exos/ex$n.py | tee sorties_ex$n.txt
done
echo "\nTerminé. Exercice 8 (deux PC) : voir EXERCICES.md."
