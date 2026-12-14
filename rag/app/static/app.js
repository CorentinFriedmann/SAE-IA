"use strict";

const chat = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("question");
const send = document.getElementById("send");
const tpl = document.getElementById("tpl-msg");
const history = []; // tours précédents envoyés au serveur pour les questions de suivi

// --- État du service ------------------------------------------------------------------------------

async function refreshStatus() {
  const box = document.getElementById("status");
  const text = document.getElementById("status-text");
  try {
    const r = await fetch("/health");
    const h = await r.json();
    box.classList.toggle("ok", h.status === "prêt");
    box.classList.toggle("err", h.status === "erreur");
    text.textContent = h.status === "prêt"
      ? `${h.llm_model} · ${h.embed_model} · ${h.chunks} extraits`
      : `${h.status}${h.error ? " : " + h.error : ""}`;
    box.title = text.textContent;
    if (h.status !== "prêt") setTimeout(refreshStatus, 3000);
  } catch {
    box.classList.add("err");
    text.textContent = box.title = "service injoignable";
    setTimeout(refreshStatus, 5000);
  }
}

// --- Rendu Markdown minimal et sûr (le texte est échappé avant toute mise en forme) --------------

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function inline(s) {
  // Citations d'abord (le motif d'URL s'arrête ensuite au « < » du bouton), puis liens, gras, italique, code.
  // Le texte est déjà échappé : une URL s'arrête avant une entité (&quot; &#39; &lt; &gt;), un crochet ou sa ponctuation finale.
  return s
    .replace(/\[(\d{1,2})\]/g, '<button type="button" class="cite" data-ref="$1">$1</button>')
    .replace(/https?:\/\/(?:(?!&quot;|&#39;|&lt;|&gt;)[^\s<)»\[\]])+/g, url => {
      const [, href, tail] = url.match(/^(.*?)([.,;:!?]*)$/);
      return `<a href="${href}" target="_blank" rel="noopener noreferrer">${href}</a>${tail}`;
    })
    .replace(/`([^`<]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*<]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^*\w])\*([^*\s<][^*<]*)\*/g, "$1<em>$2</em>");
}

function renderMarkdown(md) {
  const lines = escapeHtml(md).split("\n");
  let html = "", list = null;
  const close = () => { if (list) { html += `</${list}>`; list = null; } };
  for (const raw of lines) {
    const line = raw.trimEnd();
    let m;
    if ((m = line.match(/^\s*[-*•]\s+(.*)$/))) {
      if (list !== "ul") { close(); html += "<ul>"; list = "ul"; }
      html += `<li>${inline(m[1])}</li>`;
    } else if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) {
      if (list !== "ol") { close(); html += "<ol>"; list = "ol"; }
      html += `<li>${inline(m[1])}</li>`;
    } else if (!line.trim()) {
      close();
    } else {
      close();
      const h = line.match(/^#{1,4}\s+(.*)$/);
      html += h ? `<p><strong>${inline(h[1])}</strong></p>` : `<p>${inline(line)}</p>`;
    }
  }
  close();
  return html;
}

// --- Messages ------------------------------------------------------------------------------------

function addMessage(kind) {
  document.getElementById("welcome")?.remove();
  const node = tpl.content.firstElementChild.cloneNode(true);
  node.classList.add(kind);
  chat.appendChild(node);
  chat.scrollTop = chat.scrollHeight;
  return node;
}

function renderSources(node, sources, cited = []) {
  const box = node.querySelector(".sources");
  box.innerHTML = "";
  for (const s of sources) {
    const card = document.createElement("div");
    card.className = "source" + (cited.includes(s.ref) ? " cited" : "");
    card.dataset.ref = s.ref;
    const score = s.score == null ? "" : ` · similarité ${s.score.toFixed(2)}`;
    const page = s.page ? ` · p. ${s.page}` : "";
    card.innerHTML = `
      <div class="head"><span class="num">[${s.ref}]</span><span class="title">${escapeHtml(s.title || "")}</span></div>
      <div class="where">${escapeHtml(s.section || "")}${page}</div>
      <div class="where">${escapeHtml(s.category || "")} · <code>${escapeHtml(s.source || "")}</code>${score}</div>
      <details><summary>Extrait</summary><div class="excerpt">${escapeHtml(s.excerpt || "")}</div></details>`;
    box.appendChild(card);
  }
}

function fmt(ms) {
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)} s` : `${Math.round(ms)} ms`;
}

function renderMeta(node, d) {
  const t = d.timings || {};
  const parts = [`recherche ${fmt(t.retrieval_ms || 0)}`];
  if (t.ttft_ms) parts.push(`1er mot ${fmt(t.ttft_ms)}`);
  parts.push(`total ${fmt(t.total_ms || 0)}`);
  if (t.tokens_per_s) parts.push(`${t.tokens_per_s} tokens/s`);
  parts.push(d.model);
  node.querySelector(".meta").textContent = parts.join(" · ");
}

chat.addEventListener("click", e => {
  const btn = e.target.closest(".cite");
  if (!btn) return;
  const card = btn.closest(".msg")?.querySelector(`.source[data-ref="${btn.dataset.ref}"]`);
  if (!card) return;
  card.scrollIntoView({ behavior: "smooth", block: "nearest" });
  card.querySelector("details").open = true;
  card.classList.add("flash");
  setTimeout(() => card.classList.remove("flash"), 1200);
});

// --- Envoi d'une question (flux SSE via fetch) -----------------------------------------------------

async function ask(question) {
  const user = addMessage("user");
  user.querySelector(".bubble").textContent = question;
  const bot = addMessage("bot");
  const bubble = bot.querySelector(".bubble");
  bubble.classList.add("typing");
  send.disabled = true;

  let answer = "";
  try {
    const r = await fetch("/api/ask/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, history: history.slice(-4) }),
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({}));
      const d = err.detail;
      throw new Error(Array.isArray(d) ? d.map(x => x.msg).join(" ; ") : (d || `HTTP ${r.status}`));
    }
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let sep;
      while ((sep = buffer.indexOf("\n\n")) >= 0) {
        const block = buffer.slice(0, sep);
        buffer = buffer.slice(sep + 2);
        const event = (block.match(/^event: (.*)$/m) || [])[1];
        const data = JSON.parse((block.match(/^data: (.*)$/m) || [])[1] || "{}");
        if (event === "sources") {
          renderSources(bot, data.sources);
        } else if (event === "token") {
          answer += data.text;
          bubble.innerHTML = renderMarkdown(answer);
        } else if (event === "done") {
          answer = data.answer;
          bubble.innerHTML = renderMarkdown(answer);
          renderSources(bot, data.sources, data.cited);
          renderMeta(bot, data);
          if (data.refused) bot.classList.add("refused");
        } else if (event === "error") {
          throw new Error(data.detail);
        }
        chat.scrollTop = chat.scrollHeight;
      }
    }
    history.push({ role: "user", content: question }, { role: "assistant", content: answer });
  } catch (err) {
    bot.classList.add("error");
    bubble.textContent = `Erreur : ${err.message}`;
  } finally {
    bubble.classList.remove("typing");
    send.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", e => {
  e.preventDefault();
  const q = input.value.trim();
  if (q.length < 2 || send.disabled) return;
  input.value = "";
  input.style.height = "auto";
  ask(q);
});

input.addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});
input.addEventListener("input", () => { input.style.height = "auto"; input.style.height = input.scrollHeight + "px"; });

document.querySelectorAll(".suggestions button").forEach(b => b.addEventListener("click", () => ask(b.textContent)));

refreshStatus();
