"use strict";

const $ = (selector) => document.querySelector(selector);
const chatEl = $("#chat"), form = $("#form"), input = $("#input"), send = $("#send");
const modeEl = $("#mode"), modelEl = $("#model"), modeSelect = $("#modeSelect");
const tempEl = $("#temperature"), tempValue = $("#tempValue");
const deepEl = $("#deep"), webEl = $("#web"), fileEl = $("#file");
const attachmentEl = $("#attachment");

const STORAGE_KEY = "fable52.messages.v2";
const WELCOME =
  "Hi! I'm **Fable 5.2 Superpowerful v2.2.1** — free, open-source, and local.\n\n" +
  "Pick a model and mode above, turn on **Deep Think ×2** for harder questions, " +
  "attach a file with 📎, or try `/help`. If Ollama isn't running yet, I'll use demo mode.";

let messages = loadMessages();
let attachment = null;

function loadMessages() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(saved) ? saved.filter((m) => m && m.content) : [];
  } catch {
    return [];
  }
}

function saveMessages() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(messages.slice(-60))); } catch {}
}

function escapeHtml(text) {
  return text.replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

/* Small safe Markdown renderer: HTML is escaped first, then a few
   formatting rules are applied. Raw HTML from a model can never run. */
function renderMarkdown(text) {
  const blocks = [];
  let safe = escapeHtml(text).replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    blocks.push(`<pre><code>${code}</code></pre>`);
    return `\u0000${blocks.length - 1}\u0000`;
  });

  safe = safe
    .replace(/`([^`\n]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|\W)\*([^*\n]+)\*/g, "$1<em>$2</em>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');

  const lines = safe.split("\n");
  const html = [];
  let inList = false;
  for (const line of lines) {
    const item = line.match(/^\s*[-•]\s+(.*)$/);
    if (item) {
      if (!inList) { html.push("<ul>"); inList = true; }
      html.push(`<li>${item[1]}</li>`);
      continue;
    }
    if (inList) { html.push("</ul>"); inList = false; }
    if (/^\u0000\d+\u0000$/.test(line.trim())) html.push(line.trim());
    else if (line.trim()) html.push(`<p>${line}</p>`);
  }
  if (inList) html.push("</ul>");

  return html.join("").replace(/\u0000(\d+)\u0000/g, (_, i) => blocks[Number(i)]);
}

function addMessage(role, text, sources = []) {
  const article = document.createElement("article");
  article.className = `message ${role === "user" ? "user" : "assistant"}`;

  const name = document.createElement("strong");
  name.textContent = role === "user" ? "You" : "Fable";

  const body = document.createElement("div");
  body.className = "body";
  body.innerHTML = renderMarkdown(text);
  article.append(name, body);

  if (sources.length) {
    const box = document.createElement("div");
    box.className = "sources";
    box.textContent = "Sources";
    sources.forEach((source, i) => {
      const link = document.createElement("a");
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = `[${i + 1}] ${source.title}`;
      box.append(link);
    });
    article.append(box);
  }

  if (role === "assistant" && text) {
    const copy = document.createElement("button");
    copy.className = "copy";
    copy.type = "button";
    copy.textContent = "Copy";
    copy.addEventListener("click", async () => {
      await navigator.clipboard.writeText(text).catch(() => {});
      copy.textContent = "Copied ✓";
      setTimeout(() => { copy.textContent = "Copy"; }, 1500);
    });
    article.append(copy);
  }

  chatEl.append(article);
  chatEl.scrollTop = chatEl.scrollHeight;
  return body;
}

function renderHistory() {
  chatEl.replaceChildren();
  if (!messages.length) addMessage("assistant", WELCOME);
  else messages.forEach((m) => addMessage(m.role, m.display || m.content));
}

function currentOptions() {
  return {
    model: modelEl.value || undefined,
    mode: modeSelect.value,
    temperature: Number(tempEl.value),
    deep: deepEl.checked || modeSelect.value === "deep",
    web: webEl.checked,
  };
}

async function ask(text) {
  let content = text;
  if (attachment) {
    content += `\n\n[Attached file: ${attachment.name}]\n${attachment.text}`;
  }
  messages.push({ role: "user", content, display: text });
  saveMessages();
  addMessage("user", text);
  attachment = null;
  fileEl.value = "";
  attachmentEl.hidden = true;

  send.disabled = true;
  const status = document.createElement("div");
  status.className = "status";
  status.textContent = "Thinking…";
  chatEl.append(status);
  chatEl.scrollTop = chatEl.scrollHeight;

  let reply = "";
  let body = null;
  let label = "";
  let sources = [];

  try {
    const response = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        messages: messages.map(({ role, content: c }) => ({ role, content: c })),
        options: currentOptions(),
      }),
    });
    if (!response.ok || !response.body) throw new Error(`Server returned ${response.status}`);

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";
      for (const line of lines) {
        if (!line.trim()) continue;
        const event = JSON.parse(line);
        if (event.type === "status") status.textContent = event.content;
        if (event.type === "token") {
          if (!body) { status.remove(); body = addMessage("assistant", ""); }
          reply += event.content;
          body.innerHTML = renderMarkdown(reply);
          chatEl.scrollTop = chatEl.scrollHeight;
        }
        if (event.type === "done") { label = event.mode; sources = event.sources || []; }
      }
    }
    if (!reply) throw new Error("Empty reply");
    status.remove();
    if (sources.length) {
      // Re-render once so source links and the Copy button appear.
      body.closest(".message").remove();
      addMessage("assistant", reply, sources);
    } else if (body && !body.closest(".message").querySelector(".copy")) {
      body.closest(".message").remove();
      addMessage("assistant", reply);
    }
    modeEl.textContent = label || "Ready";
    messages.push({ role: "assistant", content: reply });
    saveMessages();
  } catch (error) {
    status.remove();
    addMessage("assistant",
      "I couldn't reach the local server. Start it with `python3 server.py`, then refresh this page.");
    modeEl.textContent = "Offline";
  } finally {
    send.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  ask(text);
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".suggestions button").forEach((button) => {
  button.addEventListener("click", () => ask(button.textContent.trim()));
});

tempEl.addEventListener("input", () => { tempValue.textContent = Number(tempEl.value).toFixed(1); });
modeSelect.addEventListener("change", () => {
  const defaults = { general: .7, deep: .4, coding: .2, study: .5, writing: .9, hindi: .7, research: .3, business: .6 };
  tempEl.value = defaults[modeSelect.value] ?? .7;
  tempValue.textContent = Number(tempEl.value).toFixed(1);
  if (modeSelect.value === "deep") deepEl.checked = true;
});

$("#newChat").addEventListener("click", () => {
  messages = [];
  saveMessages();
  renderHistory();
  input.focus();
});

$("#exportChat").addEventListener("click", () => {
  const text = messages
    .map((m) => `## ${m.role === "user" ? "You" : "Fable"}\n\n${m.display || m.content}`)
    .join("\n\n");
  const url = URL.createObjectURL(new Blob([text || WELCOME], { type: "text/markdown" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "fable-5-2-chat.md";
  link.click();
  URL.revokeObjectURL(url);
});

$("#speak").addEventListener("click", () => {
  const last = [...messages].reverse().find((m) => m.role === "assistant");
  if (!last || !("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  speechSynthesis.speak(new SpeechSynthesisUtterance(last.content.replace(/[*`#]/g, "")));
});

$("#mic").addEventListener("click", () => {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    input.placeholder = "Voice input isn't supported in this browser — type instead.";
    return;
  }
  const recognition = new Recognition();
  recognition.lang = "hi-IN";
  recognition.interimResults = false;
  recognition.onresult = (event) => { input.value = event.results[0][0].transcript; input.focus(); };
  recognition.start();
});

fileEl.addEventListener("change", async () => {
  const file = fileEl.files[0];
  if (!file) return;
  if (file.size > 500_000) {
    attachmentEl.textContent = "That file is too large (max 500 KB of text).";
    attachmentEl.hidden = false;
    return;
  }
  const text = (await file.text()).slice(0, 12000);
  attachment = { name: file.name, text };
  attachmentEl.textContent = `📎 ${file.name} attached — now ask your question.`;
  attachmentEl.hidden = false;
  input.focus();
});

async function loadModels() {
  try {
    const data = await (await fetch("/api/models")).json();
    modelEl.replaceChildren();

    if (data.installed_models.length) {
      const group = document.createElement("optgroup");
      group.label = "Installed on this computer ✓";
      data.installed_models.forEach((name) => group.append(new Option(name, name)));
      modelEl.append(group);
    }
    const group = document.createElement("optgroup");
    group.label = "Recommended free models (pull with Ollama)";
    data.recommended_models.forEach((item) => {
      if (!data.installed_models.includes(item.model)) {
        group.append(new Option(`${item.model} — ${item.tier}`, item.model));
      }
    });
    modelEl.append(group);

    modelEl.value = data.installed_models.includes(data.model)
      ? data.model
      : (data.installed_models[0] || data.model);
    modeEl.textContent = data.ollama_connected
      ? `Ready · ${modelEl.value}`
      : "Demo mode · install Ollama for real AI";
    if (!data.web_search_configured) webEl.title = "Set SEARXNG_URL on the server to enable web research";
  } catch {
    modeEl.textContent = "Offline";
  }
}

renderHistory();
loadModels();
