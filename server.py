#!/usr/bin/env python3
"""Fable 5.2 — Free Community Edition (Superpowerful v2.2.1).

A dependency-free local AI app:
- streams replies from a free local Ollama model,
- offers specialist modes and a two-pass Deep Think review,
- can use an optional self-hosted SearXNG instance for web research,
- includes instant built-in tools (/calc, /time, /help),
- and falls back to an honest demo mode when no model is available.

It is an unofficial community project: not Claude, not made by Anthropic,
and it contains no proprietary model weights or paid API access.
"""

from __future__ import annotations

import ast
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parent
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3.5:4b")
SEARXNG_URL = os.environ.get("SEARXNG_URL", "").rstrip("/")

BASE_PROMPT = (
    "You are Fable 5.2, a free and open-source community assistant. "
    "Be accurate, clear, kind, and practical. If you are unsure, say so "
    "instead of inventing facts. Never claim to be Claude or to be made "
    "by Anthropic. Reply in the user's language unless they ask otherwise."
)

MODES: dict[str, dict] = {
    "general": {
        "label": "General",
        "temperature": 0.7,
        "prompt": "Answer helpfully and directly. Use structure only when it helps.",
    },
    "deep": {
        "label": "Deep Think",
        "temperature": 0.4,
        "prompt": (
            "Think carefully before answering. Break the problem into parts, "
            "check assumptions, consider alternatives and edge cases, verify "
            "calculations, then give a clear final answer with the key reasoning."
        ),
    },
    "coding": {
        "label": "Coding",
        "temperature": 0.2,
        "prompt": (
            "You are an expert software engineer. Give correct, runnable code, "
            "explain important choices briefly, handle errors and edge cases, "
            "and mention how to test the result."
        ),
    },
    "study": {
        "label": "Study / Teacher",
        "temperature": 0.5,
        "prompt": (
            "Teach step by step in simple language. Start with intuition, then "
            "the formal idea, a worked example, and one practice question."
        ),
    },
    "writing": {
        "label": "Writing",
        "temperature": 0.9,
        "prompt": (
            "Write with a strong voice, vivid detail, and clean structure. "
            "Match the requested tone, length, and audience."
        ),
    },
    "hindi": {
        "label": "Hindi / Hinglish",
        "temperature": 0.7,
        "prompt": (
            "Reply mainly in the same Hindi/Hinglish style the user uses. "
            "If they write Roman Hindi, reply in Roman Hindi. Keep it natural."
        ),
    },
    "research": {
        "label": "Research",
        "temperature": 0.3,
        "prompt": (
            "Analyse like a researcher: define the question, separate facts "
            "from opinions, compare viewpoints, note uncertainty, and cite "
            "provided sources by number when sources are supplied."
        ),
    },
    "business": {
        "label": "Business",
        "temperature": 0.6,
        "prompt": (
            "Think like a practical founder/operator. Focus on customers, "
            "costs, risks, priorities, and concrete next actions with numbers."
        ),
    },
}

# Free/open models people can pull with Ollama. Bigger usually means smarter
# but slower and more RAM-hungry; the app itself cannot exceed the model.
RECOMMENDED_MODELS = [
    {"tier": "Fast · ~4 GB RAM", "model": "qwen3:1.7b", "use": "Everyday chat on modest laptops"},
    {"tier": "Balanced · ~8 GB RAM", "model": "qwen3.5:4b", "use": "Strong general chat, Hindi/English, images"},
    {"tier": "Coding/Maths · ~8 GB RAM", "model": "phi4-mini", "use": "Programming and maths on a small laptop"},
    {"tier": "Reasoning · ~8 GB RAM", "model": "deepseek-r1:8b", "use": "Step-by-step reasoning (close other apps)"},
    {"tier": "Powerful · ~16 GB RAM", "model": "qwen3.5:9b", "use": "Best all-round pick for most laptops"},
    {"tier": "Images/Audio · ~16 GB RAM", "model": "gemma4:e4b", "use": "Fast replies with image and audio input"},
    {"tier": "Maximum · ~32 GB+ RAM", "model": "qwen3.6:27b", "use": "Highest quality in this list; slow without a GPU"},
    {"tier": "Maximum coding · ~32 GB+ RAM", "model": "qwen3-coder:30b", "use": "Serious coding on a big machine"},
    {"tier": "Maximum reasoning · ~32 GB+ RAM", "model": "gpt-oss:20b", "use": "Hardest problems; needs room to breathe"},
    {"tier": "Maximum images · ~32 GB+ RAM", "model": "gemma4:26b", "use": "Top quality with image input"},
]

MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,120}$")


def last_user_text(messages: list[dict]) -> str:
    for message in reversed(messages):
        if message.get("role") == "user":
            return str(message.get("content", "")).strip()
    return ""


def demo_reply(messages: list[dict]) -> str:
    last_user = last_user_text(messages)
    lowered = last_user.lower()
    if any(word in lowered for word in ("hello", "hi", "hey", "namaste")):
        return (
            "Hello! I'm running in free demo mode right now. Install Ollama "
            "and run `ollama pull qwen3.5:4b` (or `qwen3:1.7b` on a small "
            "laptop) to unlock real AI replies — no API key needed. "
            "Tip: `/calc 25*48`, `/time`, and `/help` already work offline."
        )
    if "who are you" in lowered or "your name" in lowered:
        return (
            "I'm Fable 5.2, a free community edition project. I'm not Claude "
            "and I'm not made by Anthropic; I'm an open-source app that runs "
            "open models locally."
        )
    if not last_user:
        return "Send me a message to get started."
    return (
        f"Demo mode received your message: “{last_user}”\n\n"
        "For full AI replies for free: install Ollama, run "
        "`ollama pull qwen3.5:4b`, then restart this app with "
        "`python3 server.py` and pick that model at the top."
    )


# --- Built-in instant tools -------------------------------------------------

_CALC_FUNCS = {
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "abs": abs, "round": round, "min": min, "max": max,
    "floor": math.floor, "ceil": math.ceil,
}
_CALC_NAMES = {"pi": math.pi, "e": math.e}


def safe_calculate(expression: str) -> float:
    """Evaluate a maths expression without eval()."""
    tree = ast.parse(expression, mode="eval")

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in _CALC_NAMES:
            return _CALC_NAMES[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(
            node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
        ):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and (abs(right) > 12 or abs(left) > 1e6):
                raise ValueError("power too large")
            ops = {
                ast.Add: lambda: left + right, ast.Sub: lambda: left - right,
                ast.Mult: lambda: left * right, ast.Div: lambda: left / right,
                ast.FloorDiv: lambda: left // right, ast.Mod: lambda: left % right,
                ast.Pow: lambda: left ** right,
            }
            return ops[type(node.op)]()
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in _CALC_FUNCS and not node.keywords:
            return float(_CALC_FUNCS[node.func.id](*[visit(a) for a in node.args]))
        raise ValueError("unsupported expression")

    return visit(tree)


def tool_reply(messages: list[dict]) -> str | None:
    text = last_user_text(messages)
    lowered = text.lower()
    if lowered in ("/help", "help"):
        return (
            "**Fable 5.2 tools**\n"
            "- `/calc 25*48 + sqrt(144)` — instant calculator\n"
            "- `/time` — current local date and time\n"
            "- Attach a text/code file with the 📎 button to ask about it\n"
            "- Turn on **Deep Think** for a draft → self-review → final answer\n"
            "- Pick a bigger model at the top for smarter replies (needs more RAM)"
        )
    if lowered in ("/time", "/date"):
        return "Current local time: **" + datetime.now().strftime("%A, %d %B %Y, %I:%M %p") + "**"
    if lowered.startswith("/calc "):
        expression = text[6:].strip()
        try:
            result = safe_calculate(expression)
        except Exception as exc:
            return f"Calculator error for `{expression}`: {exc}"
        pretty = f"{result:,.10g}"
        return f"`{expression}` = **{pretty}**"
    return None


# --- Optional web research via self-hosted SearXNG --------------------------

def search_web(query: str, limit: int = 5) -> list[dict]:
    if not SEARXNG_URL or not query:
        return []
    url = f"{SEARXNG_URL}/search?" + urllib.parse.urlencode(
        {"q": query[:300], "format": "json"}
    )
    request = urllib.request.Request(url, headers={"User-Agent": "Fable5.2/2.2.1"})
    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))
    sources = []
    for item in data.get("results", [])[:limit]:
        if item.get("url"):
            sources.append({
                "title": str(item.get("title", item["url"]))[:160],
                "url": str(item["url"]),
                "snippet": str(item.get("content", ""))[:500],
            })
    return sources


# --- Ollama -----------------------------------------------------------------

def installed_models() -> list[str]:
    try:
        with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=2) as response:
            data = json.loads(response.read().decode("utf-8"))
        return [m["name"] for m in data.get("models", []) if m.get("name")]
    except Exception:
        return []


def clean_options(raw: dict) -> dict:
    mode = str(raw.get("mode", "general"))
    if mode not in MODES:
        mode = "general"
    model = str(raw.get("model") or OLLAMA_MODEL)
    if not MODEL_RE.match(model):
        model = OLLAMA_MODEL
    try:
        temperature = float(raw.get("temperature", MODES[mode]["temperature"]))
    except (TypeError, ValueError):
        temperature = MODES[mode]["temperature"]
    return {
        "mode": mode,
        "model": model,
        "temperature": max(0.0, min(1.5, temperature)),
        "deep": bool(raw.get("deep")),
        "web": bool(raw.get("web")),
    }


def build_messages(messages: list[dict], options: dict, sources: list[dict]) -> list[dict]:
    system = BASE_PROMPT + " " + MODES[options["mode"]]["prompt"]
    built = [{"role": "system", "content": system}]
    if sources:
        context = "\n\n".join(
            f"[{i}] {s['title']}\n{s['url']}\n{s['snippet']}"
            for i, s in enumerate(sources, 1)
        )
        built.append({
            "role": "system",
            "content": (
                "Use these web sources when relevant and cite them like [1]. "
                "If they don't answer the question, say so.\n\n" + context
            ),
        })
    built.extend(messages)
    return built


def _ollama_request(messages: list[dict], options: dict, stream: bool):
    payload = {
        "model": options["model"],
        "stream": stream,
        "messages": messages,
        "options": {"temperature": options["temperature"], "num_ctx": 8192},
    }
    return urllib.request.Request(
        f"{OLLAMA_HOST}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )


def ollama_once(messages: list[dict], options: dict) -> str:
    with urllib.request.urlopen(_ollama_request(messages, options, False), timeout=600) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data["message"]["content"]


def ollama_stream(messages: list[dict], options: dict) -> Iterator[str]:
    with urllib.request.urlopen(_ollama_request(messages, options, True), timeout=600) as r:
        for line in r:
            if not line.strip():
                continue
            chunk = json.loads(line.decode("utf-8"))
            token = chunk.get("message", {}).get("content", "")
            if token:
                yield token
            if chunk.get("done"):
                break


def review_messages(built: list[dict], draft: str) -> list[dict]:
    return [
        *built,
        {"role": "assistant", "content": draft},
        {
            "role": "user",
            "content": (
                "Now silently review your draft: fix factual, logical, and "
                "calculation errors, remove repetition, add anything important "
                "that is missing, and then output ONLY the improved final "
                "answer. Do not mention the draft or the review."
            ),
        },
    ]


def prepare(messages: list[dict], options: dict) -> tuple[list[dict], list[dict]]:
    sources: list[dict] = []
    if options["web"]:
        try:
            sources = search_web(last_user_text(messages))
        except Exception:
            sources = []
    return build_messages(messages, options, sources), sources


def mode_label(options: dict, sources: list[dict]) -> str:
    label = f"{options['model']} · {MODES[options['mode']]['label']}"
    if options["deep"]:
        label += " · Deep Think ×2"
    if sources:
        label += f" · {len(sources)} web sources"
    return label


def generate_reply(messages: list[dict], options: dict) -> tuple[str, str, list[dict]]:
    tool = tool_reply(messages)
    if tool:
        return tool, "Built-in tool · instant", []
    built, sources = prepare(messages, options)
    try:
        draft = ollama_once(built, options)
        reply = ollama_once(review_messages(built, draft), options) if options["deep"] else draft
        return reply, mode_label(options, sources), sources
    except Exception:
        return demo_reply(messages), "Free demo mode", []


def stream_reply(messages: list[dict], options: dict) -> Iterator[dict]:
    tool = tool_reply(messages)
    if tool:
        yield {"type": "token", "content": tool}
        yield {"type": "done", "mode": "Built-in tool · instant", "sources": []}
        return

    if options["web"]:
        yield {"type": "status", "content": "Searching the web…" if SEARXNG_URL else "Web search is not configured (set SEARXNG_URL); answering from the model."}
    built, sources = prepare(messages, options)

    try:
        if options["deep"]:
            yield {"type": "status", "content": "Deep Think: drafting an answer…"}
            draft = ollama_once(built, options)
            yield {"type": "status", "content": "Deep Think: reviewing and improving it…"}
            final_messages = review_messages(built, draft)
        else:
            final_messages = built
        sent_any = False
        for token in ollama_stream(final_messages, options):
            sent_any = True
            yield {"type": "token", "content": token}
        if not sent_any:
            raise ValueError("empty model reply")
        yield {"type": "done", "mode": mode_label(options, sources), "sources": sources}
    except Exception:
        reply = demo_reply(messages)
        for word in reply.split(" "):
            yield {"type": "token", "content": word + " "}
        yield {"type": "done", "mode": "Free demo mode", "sources": []}


# --- HTTP server --------------------------------------------------------------

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        print(f"{self.address_string()} - {format % args}")

    def send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path in ("/api/health", "/api/models"):
            models = installed_models()
            self.send_json(200, {
                "ok": True,
                "name": "Fable 5.2 Free Community Edition",
                "version": "2.2.1",
                "model": OLLAMA_MODEL,
                "ollama_connected": bool(models),
                "installed_models": models,
                "recommended_models": RECOMMENDED_MODELS,
                "modes": {k: v["label"] for k, v in MODES.items()},
                "web_search_configured": bool(SEARXNG_URL),
            })
            return
        if path == "/":
            self.path = "/index.html"
        super().do_GET()

    def _read_request(self) -> tuple[list[dict], dict] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 2_000_000:
                raise ValueError("request too large")
            data = json.loads(self.rfile.read(length) or b"{}")
            raw_messages = data.get("messages", [])
            if not isinstance(raw_messages, list):
                raise ValueError("messages must be a list")
            messages = [
                {
                    "role": m.get("role") if m.get("role") in ("user", "assistant") else "user",
                    "content": str(m.get("content", ""))[:16000],
                }
                for m in raw_messages[-30:]
                if isinstance(m, dict) and str(m.get("content", "")).strip()
            ]
            return messages, clean_options(data.get("options") or {})
        except Exception as exc:
            self.send_json(400, {"error": f"Invalid request: {exc}"})
            return None

    def do_POST(self) -> None:  # noqa: N802
        path = urllib.parse.urlparse(self.path).path
        if path not in ("/api/chat", "/api/chat/stream"):
            self.send_json(404, {"error": "Not found"})
            return
        parsed = self._read_request()
        if parsed is None:
            return
        messages, options = parsed

        if path == "/api/chat":
            reply, label, sources = generate_reply(messages, options)
            self.send_json(200, {"reply": reply, "mode": label, "sources": sources})
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        try:
            for event in stream_reply(messages, options):
                self.wfile.write((json.dumps(event) + "\n").encode("utf-8"))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Fable 5.2 Superpowerful v2.2.1 running at http://{HOST}:{PORT}")
    print(f"Default model: {OLLAMA_MODEL} via {OLLAMA_HOST} (demo fallback on)")
    print("Web research:", SEARXNG_URL or "off (set SEARXNG_URL to enable)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
