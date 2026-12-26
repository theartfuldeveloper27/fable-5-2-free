# Fable 5.2 — Free Community Edition (Hindi Guide) 🇮🇳

Ye ek **bilkul free, open-source AI chat app** hai jo koi bhi apne computer
par chala sakta hai. No account, no API key, no paisa.

> Ye Anthropic ka Claude nahi hai aur usse juda bhi nahi hai. Ye ek
> community project hai jo free local AI models (Ollama) ke saath chalta hai.

## Sabse aasan tareeka (1 click)

1. Is folder ko download / unzip karo.
2. **Windows:** `start-windows.bat` par double-click karo.
   **Mac / Linux:** terminal me `./start-mac-linux.sh` chalao.
3. Browser me <http://localhost:8000> khul jayega. Chat shuru karo!

Demo mode turant chalega. Asli smart replies ke liye neeche wala step karo.

## Asli AI chalana (free)

1. [Ollama](https://ollama.com/download) install karo (free hai).
2. Apne computer ki RAM ke hisaab se ek model download karo:
   - 4 GB RAM → `ollama pull qwen3:1.7b` (fast)
   - 8 GB RAM → `ollama pull qwen3.5:4b` (best balance, Hindi bhi achhi, image bhi)
   - 16 GB RAM → `ollama pull qwen3.5:9b` (aur smart, sabse best all-rounder)
   - 32 GB+ RAM → `ollama pull qwen3.6:27b` (maximum power, slow ho sakta hai)
3. Fable 5.2 wala page refresh karo aur upar se model chun lo.

## Khaas features

- **Streaming replies** — jawab word-by-word live
- **8 modes** — Coding, Deep Think, Study, Writing, Hindi/Hinglish,
  Research, Business, General
- **Deep Think ×2** — pehle draft, phir khud galtiyan check karke final jawab
- **File attach** 📎 — file dekar uspar sawaal poochho
- **Voice** 🎤🔊 — bolkar poochho, jawab suno
- **Private** — chat tumhare computer par hi rehti hai, koi tracking nahi

## Problem aaye to?

- **Page nahi khula?** Check karo ki start wali window/terminal chal rahi hai,
  phir browser me `http://localhost:8000` kholo.
- **"Python nahi mila"?** <https://www.python.org/downloads/> se Python
  install karo. Windows par install karte time
  **"Add python.exe to PATH"** zaroor tick karna.
- **Jawab slow hai?** Chhota model chuno, jaise `qwen3:1.7b`.
- **Model list khaali hai?** Ollama chal raha hai ya nahi check karo,
  phir page refresh karo.

Licence: MIT — use karo, badlo, baanto, sab free hai. ❤️
