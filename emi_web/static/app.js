const input     = document.getElementById("input");
const sendBtn   = document.getElementById("send");
const messages  = document.getElementById("messages");
const avatar    = document.getElementById("avatar");
const inputPanel = document.getElementById("input-panel");

const vizBtn    = document.getElementById("toggleViz");
const vizPanel  = document.getElementById("viz-panel");
const ctx       = document.getElementById("vizChart").getContext("2d");

const themeBtn  = document.getElementById("toggleTheme");
const charCount = document.getElementById("char-counter");
const typingEl  = document.getElementById("typing-indicator");

/* ── Avatar map ───────────────────────────────────────── */
const moodToImage = {
  idle:     "/static/assets/emi_idle.png",
  happy:    "/static/assets/emi_happy.png",
  thinking: "/static/assets/emi_thinking.png",
  angry:    "/static/assets/emi_angry.png",
  sad:      "/static/assets/emi_crying.png",
  sleeping: "/static/assets/emi_sleeping.png"
};

const moodColors = {
  idle: "#3b82f6", happy: "#22c55e", thinking: "#f59e0b",
  angry: "#ef4444", sad: "#8b5cf6", sleeping: "#6b7280"
};

/* ── Mobile keyboard handling ─────────────────────────── */
if (window.visualViewport) {
  window.visualViewport.addEventListener("resize", () => {
    const vh = window.innerHeight;
    const vvHeight = window.visualViewport.height;
    const keyboardHeight = vh - vvHeight;
    inputPanel.style.bottom = keyboardHeight > 0 ? `${keyboardHeight}px` : "0px";
    const totalBottomArea = keyboardHeight + inputPanel.offsetHeight;
    document.documentElement.style.setProperty("--total-bottom-offset", `${totalBottomArea}px`);
    scrollToBottom();
  });
}

/* ── Emotion chart ────────────────────────────────────── */
let step = 0;
const chart = new Chart(ctx, {
  type: "line",
  data: {
    labels: [],
    datasets: [
      { label: "Valence",       data: [], borderColor: "#ef4444" },
      { label: "Arousal",       data: [], borderColor: "#f59e0b" },
      { label: "Vulnerability", data: [], borderColor: "#3b82f6" },
      { label: "Tension",       data: [], borderColor: "#8b5cf6" }
    ]
  },
  options: {
    responsive: true,
    maintainAspectRatio: true,
    scales: { y: { min: -1, max: 1 } },
    plugins: {
      tooltip: {
        callbacks: {
          label: (ctx) => `${ctx.dataset.label}: ${ctx.parsed.y.toFixed(3)}`
        }
      }
    }
  }
});

/* ── Toggle visualizer (slide) ────────────────────────── */
vizBtn.onclick = () => {
  vizPanel.classList.toggle("viz-hidden");
  vizBtn.classList.toggle("active", !vizPanel.classList.contains("viz-hidden"));
};

/* ── Theme toggle ─────────────────────────────────────── */
themeBtn.onclick = () => {
  const html = document.documentElement;
  const isDark = html.getAttribute("data-theme") === "dark";
  html.setAttribute("data-theme", isDark ? "light" : "dark");
  themeBtn.textContent = isDark ? "\u2600\ufe0f" : "\uD83C\uDF19";
};

/* ── Map snapshot → UI mood ───────────────────────────── */
function mapUiMood(snapshot) {
  if (!snapshot) return "idle";
  const mode  = snapshot.response_mode;
  const anger = snapshot.state?.anger_level ?? 0;
  if (mode === "SILENT") return "sleeping";
  if ((mode === "COLD" || mode === "REFUSAL") && anger >= 1) return "angry";
  if (mode === "SHORT") return "thinking";
  if (mode === "NORMAL" && anger === 0) return "idle";
  return "idle";
}

/* ── Scroll helper ────────────────────────────────────── */
function scrollToBottom() {
  const anchor = document.getElementById("scroll-anchor");
  if (!anchor) return;
  setTimeout(() => anchor.scrollIntoView({ block: "end", behavior: "smooth" }), 50);
}

/* ── Timestamp helper ─────────────────────────────────── */
function timeStamp() {
  const d = new Date();
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

/* ── Add message ──────────────────────────────────────── */
function addMsg(text, cls) {
  const div = document.createElement("div");
  div.className = `msg ${cls}`;

  const body = document.createElement("div");
  body.textContent = text;

  const ts = document.createElement("div");
  ts.className = "timestamp";
  ts.textContent = (cls === "user" ? "You" : "Emi") + " \u00b7 " + timeStamp();

  div.appendChild(body);
  div.appendChild(ts);

  const anchor = document.getElementById("scroll-anchor");
  messages.insertBefore(div, anchor);
  scrollToBottom();
}

/* ── Typing indicator ─────────────────────────────────── */
function setThinking(thinking) {
  sendBtn.disabled = thinking || !input.value.trim();
  input.disabled   = thinking;

  if (thinking) {
    typingEl.classList.add("visible");
    avatar.src = moodToImage.thinking;
    avatar.style.borderColor = moodColors.thinking;
    updateEmiBackground("thinking");
    scrollToBottom();
  } else {
    typingEl.classList.remove("visible");
  }
}

function setOffline(isOffline) {
  document.body.classList.toggle("offline", isOffline);
  document.getElementById("status").textContent = isOffline ? "Offline" : "Online";
}

/* ── Update state bar (badges) ────────────────────────── */
function updateStateBar(snapshot) {
  const gate  = snapshot.response_mode ?? "NORMAL";
  const anger = snapshot.state?.anger_level ?? 0;

  const gateEl  = document.getElementById("gateMode");
  const angerEl = document.getElementById("angerLevel");

  gateEl.textContent = gate;
  angerEl.textContent = `Anger: ${anger}`;

  angerEl.className = "badge";
  if (anger >= 2) angerEl.classList.add("high");
  else if (anger === 1) angerEl.classList.add("medium");

  /* Relationship stage */
  const rel = snapshot.relationship;
  if (rel && typeof rel === "object") {
    const stageEl = document.getElementById("relStage");
    const stageName = rel.stage_name || `Stage ${rel.stage || 1}`;
    if (stageEl) stageEl.textContent = stageName;
  }

  /* Hidden emotion */
  const hidden = snapshot.hidden_emotion;
  if (hidden && typeof hidden === "object") {
    const hidEl = document.getElementById("hiddenEmo");
    if (hidEl) hidEl.textContent = "Hidden: " + (hidden.current_hidden || "neutral");
  }

  /* Defense */
  const defense = snapshot.defense;
  if (defense && typeof defense === "object") {
    const defEl = document.getElementById("defenseMode");
    if (defEl) defEl.textContent = "Defense: " + (defense.active_defense || "none");
  }
}

function updateEmiBackground(mood) {
  const bg = document.getElementById("emi-bg");
  bg.style.backgroundImage = `url(${moodToImage[mood]})`;
}

/* ── Send message ─────────────────────────────────────── */
async function sendMsg() {
  const text = input.value.trim();
  if (!text) return;

  addMsg(text, "user");
  input.value = "";
  charCount.textContent = "0";
  sendBtn.disabled = true;
  setThinking(true);

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });

    if (!res.ok) throw new Error("Server error");
    const data = await res.json();
    setOffline(false);

    if (data.reply) addMsg(data.reply, "emi");

    const mood = mapUiMood(data.snapshot);
    avatar.src = moodToImage[mood];
    avatar.style.borderColor = moodColors[mood] || moodColors.idle;
    updateEmiBackground(mood);

    const state = data.snapshot.state;
    if (state) {
      chart.data.labels.push(step++);
      chart.data.datasets[0].data.push(state.valence);
      chart.data.datasets[1].data.push(state.arousal);
      chart.data.datasets[2].data.push(state.vulnerability);
      chart.data.datasets[3].data.push(state.tension);
      chart.update();
    }

    updateStateBar(data.snapshot);
  } catch (err) {
    console.error(err);
    setOffline(true);
    avatar.src = moodToImage.idle;
    addMsg("\u26a0\ufe0f Emi is not reachable right now.", "emi");
  } finally {
    setThinking(false);
    input.value = "";
    charCount.textContent = "0";
    sendBtn.disabled = true;
    if (document.activeElement !== input) input.focus();
  }
}

/* ── Event bindings ───────────────────────────────────── */
sendBtn.onclick = sendMsg;

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !input.disabled) sendMsg();
});

/* Character counter + send-button gate */
input.addEventListener("input", () => {
  const len = input.value.length;
  charCount.textContent = len;
  sendBtn.disabled = !input.value.trim();
});

window.addEventListener("load", () => {
  input.focus();
  sendBtn.disabled = true;
});