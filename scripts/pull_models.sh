#!/usr/bin/env bash
# Télécharge les modèles du benchmark dans le conteneur Ollama
set -euo pipefail
MODELS=("${@:-llama3.1:8b mistral:7b-instruct phi3:mini}")
for m in ${MODELS[@]}; do
  echo ">> pull $m"
  docker exec ollama ollama pull "$m"
done
docker exec ollama ollama list
