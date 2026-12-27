# Fable 5.2 — Free Community Edition ⚡

![Fable 5.2 — Free Community Edition](social-preview.svg)

**A free, open-source AI chat assistant that anyone can run on their own
computer.** Streaming replies, 8 specialist modes, Deep Think self-review,
file questions, voice, and optional web research — powered by free local
models through [Ollama](https://ollama.com).

**No account. No API key. No cost. Your chats never leave your computer.**

🇮🇳 Hindi/Hinglish guide: [README_HINDI.md](README_HINDI.md)

> **Important, honestly:** This is an unofficial community project by
> [Aniruddh Saxena](https://github.com/theartfuldeveloper27)
> (The Artful Developers). It is **not Claude**, is not made by Anthropic,
> and does not include Anthropic's proprietary model, weights, or paid API
> access. The app is the "car"; the free local model you download through
> Ollama is the "engine". Quality and speed depend on the model you pick
> and your computer's RAM/GPU.

---

## 🎁 Benefits — why use Fable 5.2?

- **100% free** — no subscription, no API key, no account, ever
- **Unlimited messages** — the AI runs on *your* computer, so nobody
  counts your chats or stops you at a daily limit
- **Works offline** — after the one-time model download, chat works
  without internet (only optional web research needs internet)
- **Private** — your chats stay on your computer; no tracking, no server
  reading your messages
- **Hindi + English** — Hindi/Hinglish mode, plus a full
  [Hindi guide](README_HINDI.md) 🇮🇳
- **8 specialist modes** — Coding, Study/Teacher, Deep Think, Writing,
  Hindi/Hinglish, Research, Business, General
- **Deep Think ×2** — drafts, checks its own mistakes, then answers better
- **Voice + files** — speak your question, attach files, hear replies
- **Your choice of brain** — small fast model for old laptops, big smart
  model for powerful PCs (table below)
- **Open source (MIT)** — fork it, change it, share it, build on it

**Honest limits:** speed and smartness depend on your computer and the
model you download. A small model on an old laptop is fast but simpler;
the biggest models need 32 GB+ RAM and are slow without a GPU. The model
knows things up to its training date unless you enable web research.

---

## 🚀 Quick start (2 minutes)

### 🎬 Watch the 30-second setup guide

[![Fable 5.2 step-by-step setup guide](assets/setup-guide.gif)](assets/setup-guide.mp4)

The animation above shows every setup step. Click it to open the
[full setup video with sound](assets/setup-guide.mp4), or follow the same
steps in writing below.

### Step 1 — Download this project (no Git needed)

1. On this GitHub page, click the green **Code** button (top right of the
   file list).
2. Click **Download ZIP**.
3. Open your **Downloads** folder and **unzip / extract** the file
   (Windows: right-click → *Extract All*; Mac: double-click the zip).
4. Open the extracted `fable-5-2-free` folder — everything you need is
   inside it.

Or, if you use Git:

```bash
git clone https://github.com/theartfuldeveloper27/fable-5-2-free.git
cd fable-5-2-free
```

### Step 2 — Start the app (1 click, nothing to install first)

| Your system | Do this |
|---|---|
| **Windows** | Double-click `start-windows.bat` inside the folder. A black window opens — keep it open while using the app. |
| **Mac / Linux** | Open a terminal in the folder and run `./start-mac-linux.sh` |

Your browser opens <http://localhost:8000> by itself in a few seconds.
If it doesn't, open that address yourself. The app starts in
**demo mode** immediately, so you can see it working right away —
demo replies are samples; Step 3 turns on real AI.

To **stop** the app later, close that window or press `Ctrl+C` in it.

> You need **Python 3.10+** (free from
> [python.org](https://www.python.org/downloads/)). On Windows, tick
> **"Add python.exe to PATH"** while installing. The launcher tells you
> clearly if Python is missing.

### Step 3 — Get real AI replies (free, one-time setup)

1. Install [Ollama](https://ollama.com/download) — free for Windows/Mac/Linux.
   Download it, open the installer, click through it. That's it.
2. Open a terminal (**Windows:** press `Win + R`, type `cmd`, press Enter.
   **Mac:** open the *Terminal* app) and download a free model that fits
   your computer's RAM (table below). For most laptops, copy-paste:

   ```bash
   ollama pull qwen3.5:4b
   ```

   Wait for the download bar to finish. This is a one-time ~4.0 GB
   download. The model is **not** inside this repo — each user downloads
   it separately, for free, from Ollama. Nothing downloads automatically.
3. Go back to the Fable 5.2 browser tab, **refresh the page**, and pick
   `qwen3.5:4b` from the model list at the top.
4. Type your first message and press Enter. Done — unlimited local
   messages, and it even works offline after the download.

---

## 🧠 Which model should I download?

Bigger model = smarter but slower and needs more RAM. Pick your tier:

| Your computer | Command | Best for |
|---|---|---|
| ~4 GB RAM | `ollama pull qwen3:1.7b` | Fast everyday chat |
| ~8 GB RAM | `ollama pull qwen3.5:4b` | **Default pick** — strong general chat, Hindi/English, images |
| ~8 GB RAM | `ollama pull phi4-mini` | Coding and maths |
| ~8 GB RAM | `ollama pull deepseek-r1:8b` | Step-by-step reasoning (close other apps) |
| ~16 GB RAM | `ollama pull qwen3.5:9b` | Best all-round pick for most laptops |
| ~16 GB RAM | `ollama pull gemma4:e4b` | Fast, with image/audio input |
| ~32 GB+ RAM | `ollama pull qwen3.6:27b` | Maximum quality (slow without a GPU) |
| ~32 GB+ RAM | `ollama pull qwen3-coder:30b` | Maximum coding |
| ~32 GB+ RAM | `ollama pull gpt-oss:20b` | Maximum reasoning |

Compare models on your own machine:

```bash
python3 benchmark.py qwen3.5:4b qwen3:1.7b
```

---

## ✨ Features

- **Streaming replies** — answers appear word by word, live
- **Model picker** — your installed models plus recommended free models by RAM tier
- **8 specialist modes** — General, Deep Think, Coding, Study/Teacher,
  Writing, Hindi/Hinglish, Research, Business
- **Deep Think ×2** — the model drafts an answer, reviews its own draft
  for errors, then gives an improved final answer
- **File questions** — attach text/code files (📎) and ask about them
- **Voice** — speak your question (🎤) and listen to replies (🔊)
- **Web research (optional)** — connect a self-hosted
  [SearXNG](https://docs.searxng.org/) and get answers with sources
- **Chat history** — saved in your browser, export to Markdown, copy replies
- **Instant tools** — `/calc 25*48 + sqrt(144)`, `/time`, `/help`
- **Private by design** — no account, no tracking; chats stay on your computer
- **Docker ready** — one command runs the app + Ollama together

---

## 🐳 Docker (app + Ollama together)

```bash
docker compose up --build
docker compose exec ollama ollama pull qwen3.5:4b
```

Then open <http://localhost:8000>.

## 🔎 Optional web research

Run a [SearXNG](https://docs.searxng.org/admin/installation-docker.html)
instance with JSON output enabled, then start Fable 5.2 with:

```bash
SEARXNG_URL=http://127.0.0.1:8080 python3 server.py
```

Tick **Web research** in the app and answers will cite their sources.
Without this, the model answers from its own knowledge only.

## ⚙️ Settings

```bash
PORT=8080 OLLAMA_HOST=http://127.0.0.1:11434 OLLAMA_MODEL=qwen3.5:4b python3 server.py
```

Manual start (no launcher) is just `python3 server.py`, then open
<http://localhost:8000>. The server has **zero dependencies** — Python
standard library only.

---

## ❓ FAQ

**Is it really free? Any message limit?**
Yes, free. The model runs on your own computer, so there is no daily
message limit. Your real limits are RAM, speed, and storage for the
model download.

**Why does it say "demo mode"?**
Ollama or a model isn't installed yet. Do Step 3 above, refresh the page,
and select your model.

**The page didn't open.**
Make sure the launcher window/terminal is still running, then open
<http://localhost:8000> yourself. To stop the app, press `Ctrl+C` in
that window.

**Replies are slow.**
Pick a smaller model (for example `qwen3:1.7b`) or close other heavy
apps. A GPU helps a lot with big models.

**The model list is empty.**
Check Ollama is running (`ollama list` in a terminal), pull a model,
then refresh the page.

**Does it work offline?**
Yes — after the one-time model download, chat works fully offline.
Web research is the only feature that needs internet, and it's optional.

**Is this Claude / made by Anthropic?**
No. It's an independent community project that runs free open models
locally. Please don't present it as Claude.

**Can I use it commercially?**
This project's code is MIT-licensed. Each model has its own licence —
check the model page on Ollama before commercial use.

---

## 🗂️ Project structure

```text
.
├── index.html / styles.css / app.js    # Chat interface
├── server.py                           # Streaming server + modes + tools (no dependencies)
├── benchmark.py                        # Compare local models
├── test_server.py                      # Tests (11 tests)
├── Dockerfile / docker-compose.yml     # One-command Docker setup
├── .github/workflows/test.yml          # CI on every push
├── start-windows.bat                   # 1-click launcher (Windows)
├── start-mac-linux.sh                  # 1-click launcher (Mac/Linux)
├── assets/setup-guide.gif / .mp4       # 30-second setup guide video
├── README_HINDI.md                     # Hindi/Hinglish guide 🇮🇳
├── GITHUB_LAUNCH.md                    # Launch kit (description, topics, release notes)
├── CONTRIBUTING.md / CHANGELOG.md
└── LICENSE                             # MIT
```

## 🧪 Run the tests

```bash
python3 -m unittest -v
node --check app.js
```

## 🤝 Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Please do not add stolen API keys, leaked model weights, or code that
bypasses another service's payment or access controls.

## 📄 Licence

MIT — see [LICENSE](LICENSE). Use it, change it, share it. ❤️

---

Made with ❤️ by **Aniruddh Saxena** · The Artful Developers · New Delhi, India
