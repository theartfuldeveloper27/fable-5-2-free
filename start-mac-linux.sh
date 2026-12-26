#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo ""
echo " Fable 5.2 — Free Community Edition"
echo " Browser me khul raha hai: http://localhost:8000"
echo " Band karne ke liye Ctrl+C dabao."
echo ""
if ! command -v ollama >/dev/null 2>&1; then
  echo " Note: Ollama abhi nahi mila, isliye app demo mode me chalega."
  echo " Asli AI jawab ke liye: 1) https://ollama.com se Ollama install karo"
  echo " 2) phir command chalao: ollama pull qwen3.5:4b"
  echo ""
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 nahi mila. Pehle https://www.python.org/downloads/ se install karo, phir dobara chalao."
  exit 1
fi
( sleep 1
  if command -v open >/dev/null 2>&1; then open http://localhost:8000;
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open http://localhost:8000; fi
) >/dev/null 2>&1 &
exec python3 server.py
