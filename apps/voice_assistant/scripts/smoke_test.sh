#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8010}"

echo "[1/3] health"
curl -sS "$BASE_URL/voice/health" | sed -n '1,200p'
echo
echo

echo "[2/3] text query"
curl -sS -X POST "$BASE_URL/voice/query" \
  -H "Content-Type: application/json" \
  -d '{"query_text":"How much fabric is required for style A102?","include_voice":false}' | sed -n '1,240p'
echo
echo

echo "[3/3] audio-mode query (fallback text path)"
curl -sS -X POST "$BASE_URL/voice/query-audio" \
  -H "Content-Type: application/json" \
  -d '{"fallback_text":"Show roll allocation for cut order C102","include_voice":false}' | sed -n '1,240p'
echo
