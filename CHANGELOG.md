# Changelog

## 2.2.1 — First-Run Fix

- Windows launcher now waits for the server before opening the browser,
  so the first page load no longer races the startup
- Launchers explain in Hinglish, at startup, how to install Ollama and
  pull the free `qwen3.5:4b` model when Ollama is missing (demo mode
  still starts either way; nothing is downloaded automatically)
- Health endpoint now reports the correct version

## 2.2 — Newer, Stronger Free Models (Dec 2026)

- Model picker updated from Qwen2.5-era picks to current free models:
  Qwen3.5 (4B/9B), Qwen3 1.7B, Phi-4-mini, DeepSeek-R1 8B,
  Gemma 4 E4B/26B, Qwen3.6 27B, Qwen3-Coder 30B, gpt-oss 20B
- Default model is now `qwen3.5:4b`; README and Hindi guide updated

## 2.1 — For Everyone

- 1-click launchers: `start-windows.bat`, `start-mac-linux.sh`
  (browser opens automatically, friendly error if Python is missing)
- Hindi/Hinglish guide: `README_HINDI.md`
- GitHub launch kit: `GITHUB_LAUNCH.md` (description, topics, release notes)

## 2.0 — Superpowerful

- Streaming replies, token by token
- Model picker with installed + recommended free models by RAM tier
- 8 specialist modes: General, Deep Think, Coding, Study, Writing,
  Hindi/Hinglish, Research, Business
- Deep Think ×2: draft → self-review → improved final answer
- Optional web research with sources via self-hosted SearXNG
- Attach text/code files and ask questions about them
- Voice input and listen-to-reply (browser speech APIs)
- Chat history saved in the browser, export to Markdown, copy replies
- Instant built-in tools: `/calc`, `/time`, `/help`
- Safe Markdown rendering (model HTML can never run)
- Docker + Docker Compose setup, GitHub Actions tests, benchmark script

## 1.0

- First free community release: chat UI, demo mode, local Ollama bridge.
