#!/usr/bin/env python3
"""Compare local models on the same prompts.

Usage:
    python3 server.py            # in another terminal
    python3 benchmark.py qwen3.5:4b qwen3:1.7b

It calls this app's /api/chat endpoint and prints reply length and time
for each prompt, so you can see the speed/quality trade-off on your PC.
"""

import json
import sys
import time
import urllib.request

PROMPTS = [
    "Explain photosynthesis in 3 simple sentences.",
    "A train travels 240 km in 3 hours, then 150 km in 2 hours. What is its average speed? Show working.",
    "Write a Python function that returns the second largest number in a list, with a test.",
    "Mujhe ek chhoti si motivational kahani Hinglish me sunao.",
]


def ask(model: str, prompt: str) -> tuple[str, float]:
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "options": {"model": model, "mode": "general"},
    }
    request = urllib.request.Request(
        "http://127.0.0.1:8000/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.time()
    with urllib.request.urlopen(request, timeout=600) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["reply"], time.time() - start


if __name__ == "__main__":
    models = sys.argv[1:] or ["qwen3.5:4b"]
    for model in models:
        print(f"\n=== {model} ===")
        for prompt in PROMPTS:
            reply, seconds = ask(model, prompt)
            print(f"\nQ: {prompt}\n[{seconds:.1f}s · {len(reply)} chars]\n{reply[:600]}")
