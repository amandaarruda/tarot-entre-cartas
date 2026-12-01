#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")"
MODEL="${OLLAMA_MODEL:-qwen3:4b-instruct}"
OLLAMA_URL="${OLLAMA_HOST:-http://127.0.0.1:11434}"
export OLLAMA_MODEL="$MODEL"
export OLLAMA_HOST="$OLLAMA_URL"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não foi encontrado. Instale Python 3.9 ou mais recente e tente novamente."
  exit 1
fi

if ! command -v ollama >/dev/null 2>&1; then
  echo "O Ollama não foi encontrado. Instale-o em https://ollama.com/download e rode ./run.sh novamente."
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "O curl não foi encontrado. Instale o curl e rode ./run.sh novamente."
  exit 1
fi

if ! curl --silent --fail "$OLLAMA_URL/api/tags" >/dev/null 2>&1; then
  echo "Iniciando Ollama..."
  nohup ollama serve >/tmp/entre-cartas-ollama.log 2>&1 </dev/null &
  for _ in {1..30}; do
    if curl --silent --fail "$OLLAMA_URL/api/tags" >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
fi

if ! curl --silent --fail "$OLLAMA_URL/api/tags" >/dev/null 2>&1; then
  echo "Não consegui conectar ao Ollama em $OLLAMA_URL. Confira o serviço do Ollama e tente novamente."
  echo "Se ele foi iniciado pelo script, veja /tmp/entre-cartas-ollama.log."
  exit 1
fi

if ! ollama list | awk 'NR > 1 {print $1}' | grep --fixed-strings --line-regexp --quiet "$MODEL"; then
  echo "Baixando o modelo $MODEL (isso pode levar alguns minutos na primeira vez)..."
  ollama pull "$MODEL"
fi

exec python3 server.py
