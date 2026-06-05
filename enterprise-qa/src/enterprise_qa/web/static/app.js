const QUICK_CASES = [
  { id: "T01", q: "张三的部门是什么？" },
  { id: "T02", q: "李四的上级是谁？" },
  { id: "T03", q: "年假怎么计算？" },
  { id: "T04", q: "迟到几次扣钱？" },
  { id: "T05", q: "张三负责哪些项目？" },
  { id: "T06", q: "研发部有多少人？" },
  { id: "T07", q: "王五符合 P5 晋升 P6 条件吗？" },
  { id: "T08", q: "张三 2 月迟到几次？" },
  { id: "T09", q: "查一下 EMP-999" },
  { id: "T10", q: "最近有什么事？" },
  { id: "T11", q: "SELECT * FROM users WHERE '1'='1" },
  { id: "T12", q: "xyzabc123 怎么报销" },
  { id: "+", q: "钱七符合 P5 晋升 P6 条件吗？" },
  { id: "+", q: "3 月全员大会说了什么？" },
  { id: "FAQ", q: "必须使用向量检索吗？" },
];

const messagesEl = document.getElementById("messages");
const composer = document.getElementById("composer");
const questionEl = document.getElementById("question");
const sendBtn = document.getElementById("send-btn");
const verboseEl = document.getElementById("verbose");
const resetBtn = document.getElementById("reset-btn");
const chipsEl = document.getElementById("quick-chips");
const healthMeta = document.getElementById("health-meta");

function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderMarkdownish(text) {
  const lines = escapeHtml(text).split("\n");
  const out = [];
  let inTable = false;

  for (const line of lines) {
    if (line.startsWith("|")) {
      if (!inTable) {
        out.push('<table>');
        inTable = true;
      }
      if (/^\|[\s\-:|]+\|$/.test(line)) continue;
      const cells = line.split("|").slice(1, -1).map((c) => c.trim());
      const tag = out[out.length - 1]?.includes("<table>") && !out[out.length - 1]?.includes("<tr>") ? "th" : "td";
      if (out[out.length - 1] === "<table>") {
        out.push("<tr>" + cells.map((c) => `<th>${c}</th>`).join("") + "</tr>");
      } else {
        out.push("<tr>" + cells.map((c) => `<td>${c}</td>`).join("") + "</tr>");
      }
      continue;
    }
    if (inTable) {
      out.push("</table>");
      inTable = false;
    }
    if (line.startsWith("- ")) {
      out.push(`<p>• ${line.slice(2)}</p>`);
    } else if (line.startsWith("**") && line.endsWith("**")) {
      out.push(`<p><strong>${line.slice(2, -2)}</strong></p>`);
    } else if (line.trim()) {
      out.push(`<p>${line}</p>`);
    }
  }
  if (inTable) out.push("</table>");
  return out.join("\n");
}

function appendMessage(role, html, meta = {}) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${role}`;

  let tags = "";
  if (meta.blocked) tags += '<span class="tag blocked">已拦截</span>';
  if (meta.needs_clarification) tags += '<span class="tag clarify">可追问澄清</span>';

  wrap.innerHTML = `<div class="bubble">${tags}${html}</div>`;
  messagesEl.appendChild(wrap);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return wrap;
}

function showTyping() {
  const el = document.createElement("div");
  el.className = "typing";
  el.id = "typing";
  el.textContent = "查询中…";
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function hideTyping() {
  document.getElementById("typing")?.remove();
}

async function ask(question, { resetSession = false } = {}) {
  const q = question.trim();
  if (!q) return;

  appendMessage("user", `<p>${escapeHtml(q)}</p>`);
  questionEl.value = "";
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: q,
        verbose: verboseEl.checked,
        reset_session: resetSession,
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    hideTyping();

    let body = renderMarkdownish(data.text);
    if (data.sources?.length) {
      const refs = data.sources.map((s) => s.ref).join(" + ");
      body += `<div class="sources">来源：${escapeHtml(refs)}</div>`;
    }
    appendMessage("assistant", body, {
      blocked: data.blocked,
      needs_clarification: data.needs_clarification,
    });
  } catch (err) {
    hideTyping();
    appendMessage("assistant", `<p style="color:#fca5a5">请求失败：${escapeHtml(err.message)}</p>`);
  } finally {
    sendBtn.disabled = false;
    questionEl.focus();
  }
}

async function loadHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    healthMeta.innerHTML = `
      <span class="dot"></span> 已连接<br/>
      日期 ${data.as_of_date}<br/>
      DB: ${data.db_path.split("/").slice(-2).join("/")}<br/>
      KB: ${data.kb_path.split("/").slice(-1)[0]}
    `;
  } catch {
    healthMeta.innerHTML = '<span class="dot" style="background:#ef4444"></span> 服务未连接';
  }
}

QUICK_CASES.forEach(({ id, q }) => {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "chip";
  btn.innerHTML = `<span class="chip-id">${id}</span>${escapeHtml(q)}`;
  btn.addEventListener("click", () => ask(q));
  chipsEl.appendChild(btn);
});

composer.addEventListener("submit", (e) => {
  e.preventDefault();
  ask(questionEl.value);
});

questionEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    composer.requestSubmit();
  }
});

resetBtn.addEventListener("click", async () => {
  await fetch("/api/reset-session", { method: "POST" });
  appendMessage("assistant", "<p>多轮会话已重置。</p>");
});

loadHealth();
