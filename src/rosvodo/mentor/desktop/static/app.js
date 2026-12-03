const $ = (id) => document.getElementById(id);

async function api(path, opts = {}) {
  const r = await fetch(path, {
    headers: { "Content-Type": "application/json", ...opts.headers },
    ...opts,
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

function readForm() {
  return {
    ollama_host: $("ollamaHost").value,
    llm_model: $("llmModel").value,
    vlm_model: $("vlmModel").value,
    enable_rephrase: $("enableRephrase").checked,
    enable_vision: $("enableVision").checked,
    tier0_mode: $("tier0Mode").value,
  };
}

function fillForm(s) {
  $("ollamaHost").value = s.ollama_host;
  $("llmModel").value = s.llm_model;
  $("vlmModel").value = s.vlm_model;
  $("enableRephrase").checked = s.enable_rephrase;
  $("enableVision").checked = s.enable_vision;
  $("tier0Mode").value = s.tier0_mode;
}

async function loadSettings() {
  const s = await api("/api/v1/copilot/settings");
  fillForm(s);
}

async function saveSettings() {
  const body = { ...readForm() };
  await api("/api/v1/copilot/settings", { method: "PUT", body: JSON.stringify(body) });
}

async function pingOllama() {
  const el = $("ollamaStatus");
  el.textContent = "Ollama …";
  try {
    const h = await api("/api/v1/copilot/ollama/health");
    if (h.ok) {
      el.textContent = h.llm_ready && h.vlm_ready ? "Ollama ✓" : "Ollama частично";
      el.className = "badge ok";
    } else {
      el.textContent = "Ollama ✗";
      el.className = "badge err";
    }
  } catch {
    el.textContent = "Ollama ✗";
    el.className = "badge err";
  }
}

function renderHint(data) {
  const ev = data.event || {};
  $("contextLine").textContent = `${ev.app || "?"} | ${ev.window_title || "—"}`;
  $("hintText").textContent = data.text || "—";
  $("hintMeta").textContent = `[${data.step_id}] conf=${data.confidence} — ${data.reason || ""}`;
}

async function refreshHint(withVision = false) {
  const payload = JSON.stringify({ vision: withVision && $("enableVision").checked });
  const data = await api("/api/v1/copilot/hint", { method: "POST", body: payload });
  renderHint(data);
}

async function hotkeyNext() {
  const data = await api("/api/v1/copilot/hotkey", { method: "POST", body: "{}" });
  $("hintText").textContent = data.text;
}

let pollTimer = null;
function setupPoll() {
  clearInterval(pollTimer);
  if ($("autoPoll").checked) {
    pollTimer = setInterval(() => refreshHint(false).catch(console.error), 4000);
  }
}

async function init() {
  const apiEl = $("apiStatus");
  try {
    await api("/health");
    apiEl.textContent = "API ✓";
    apiEl.className = "badge ok";
  } catch {
    apiEl.textContent = "API ✗";
    apiEl.className = "badge err";
  }
  await loadSettings();
  await pingOllama();
  await refreshHint();
  setupPoll();

  $("btnSave").onclick = async () => {
    await saveSettings();
    await pingOllama();
    await refreshHint();
  };
  $("btnPing").onclick = pingOllama;
  $("btnRefresh").onclick = () => refreshHint(true);
  $("btnNext").onclick = hotkeyNext;
  $("autoPoll").onchange = setupPoll;
}

init().catch(console.error);