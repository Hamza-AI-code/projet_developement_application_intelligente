#!/bin/zsh
# Mesures pour COMPTE_RENDU.md et l'ADR 007. Depuis la racine, venv activé, Ollama lancé :
#   zsh exos/mesures_cr.sh 2>&1 | tee sorties_cr.txt
echo "===== ollama list ====="
ollama list

echo "\n===== Extraction : deux messages, avec le temps ====="
for m in "la presse 3 chauffe, 85 °C, et vibre fort depuis ce matin" \
         "fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine"; do
  echo "> $m"
  /usr/bin/time -p python -m maintai.llm "$m" 2>&1 | grep -v "^user\|^sys"
done

for config in "30 8" "150 30" "60 15"; do
  set -- ${=config}
  echo "\n===== Index : $1 mots, chevauchement $2 ====="
  python -m maintai.rag.index --taille $1 --chevauchement $2
  python -m maintai.rag.evaluate
  python -m maintai.rag.evaluate -k 1
done
echo "\n(L'index final est celui de 60 mots, chevauchement 15.)"
