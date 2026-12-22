#!/usr/bin/env bash
set -euo pipefail
name="maintai-smoke-${GITHUB_RUN_ID:-$$}"
key="$(python -c 'import secrets; print(secrets.token_hex(24))')"
trap 'docker logs "$name" 2>&1 || true; docker rm -f "$name" >/dev/null 2>&1 || true' EXIT
docker run -d --name "$name" -p 127.0.0.1::8000 \
  -e MAINTAI_API_KEY="$key" -v "$PWD/models:/app/models:ro" maintai:ci
port="$(docker port "$name" 8000/tcp | awk -F: 'NR == 1 {print $NF}')"
base="http://127.0.0.1:$port"
for attempt in {1..30}; do
  if curl -fsS --max-time 2 "$base/health" >/dev/null 2>&1; then break; fi
  sleep 1
done
curl -fsS --max-time 5 "$base/health" | python -c \
  'import json,sys; h=json.load(sys.stdin); assert h["status"]=="ok" and h["model_loaded"] is True'
curl -fsS --max-time 5 -H "Content-Type: application/json" -H "X-API-Key: $key" \
  --data-binary @releve.json "$base/v1/predict" | python -c \
  'import json,sys; p=json.load(sys.stdin); assert 0<=p["failure_probability"]<=1 and isinstance(p["alert"],bool)'
