const input = document.getElementById("input");
const send = document.getElementById("send");
const messages = document.getElementById("messages");
const avatar = document.getElementById("avatar");

const vizBtn = document.getElementById("toggleViz");
const vizPanel = document.getElementById("viz-panel");
const ctx = document.getElementById("vizChart").getContext("2d");

/* AVATAR MAP (unchanged logic, cleaner naming) */
const moodToImage = {
  idle: "/static/assets/emi_idle.png",
  happy: "/static/assets/emi_happy.png",
  thinking: "/static/assets/emi_thinking.png",
  angry: "/static/assets/emi_angry.png",
  sad: "/static/assets/emi_crying.png",
  sleeping: "/static/assets/emi_sleeping.png"
};

/* EMOTION GRAPH */
let step = 0;
const chart = new Chart(ctx, {
  type: "line",
  data: {
    labels: [],
    datasets: [
      { label: "Valence", data: [], borderColor: "#ef4444" },
      { label: "Arousal", data: [], borderColor: "#f59e0b" },
      { label: "Vulnerability", data: [], borderColor: "#3b82f6" },
      { label: "Tension", data: [], borderColor: "#8b5cf6" }
    ]
  },
  options: {
    responsive: true,
    maintainAspectRatio: true,
    scales: {
      y: { min: -1, max: 1 }
    }
  }
});

/* TOGGLE VISUALIZER */
vizBtn.onclick = () => {
  const open = vizPanel.hasAttribute("hidden");

  if (open) {
    vizPanel.removeAttribute("hidden");
    vizBtn.classList.add("active");
  } else {
    vizPanel.setAttribute("hidden", "");
    vizBtn.classList.remove("active");
  }
};

/* MAP SNAPSHOT → UI MOOD (YOUR LOGIC, CLEANED) */
function mapUiMood(snapshot) {
  if (!snapshot) return "idle";

  const mode = snapshot.response_mode;
  const anger = snapshot.state?.anger_level ?? 0;

  if (mode === "SILENT") return "sleeping";
  if ((mode === "COLD" || mode === "REFUSAL") && anger >= 1) return "angry";
  if (mode === "SHORT") return "thinking";
  if (mode === "NORMAL" && anger === 0) return "idle";

  return "idle";
}

/* CHAT UI */
function addMsg(text, cls) {
  const atBottom =
    messages.scrollHeight - messages.scrollTop - messages.clientHeight < 40;

  const div = document.createElement("div");
  div.className = `msg ${cls}`;
  div.textContent = text;
  messages.appendChild(div);

  if (atBottom) {
    messages.scrollTop = messages.scrollHeight;
  }
}

function setThinking(thinking) {
  send.disabled = thinking;

  if (thinking) {
    input.placeholder = "Emi is thinking…";
    avatar.src = moodToImage.thinking;
    updateEmiBackground("thinking");
  } else {
    input.placeholder = "Type a message…";
  }
}

function setOffline(isOffline) {
  document.body.classList.toggle("offline", isOffline);
  document.getElementById("status").textContent =
    isOffline ? "Offline" : "Online";
}

function updateStateBar(snapshot) {
  const gate = snapshot.response_mode;
  const anger = snapshot.state?.anger_level ?? 0;

  const gateEl = document.getElementById("gateMode");
  const angerEl = document.getElementById("angerLevel");

  gateEl.textContent = `Mode: ${gate}`;
  angerEl.textContent = `Anger: ${anger}`;

  angerEl.className = "";
  if (anger >= 2) angerEl.classList.add("high");
  else if (anger === 1) angerEl.classList.add("medium");
}

function updateEmiBackground(mood) {
  const bg = document.getElementById("emi-bg");
  bg.style.backgroundImage = `url(${moodToImage[mood]})`;
}

/* SEND MESSAGE */
async function sendMsg() {
  const text = input.value.trim();
  if (!text) return;

  addMsg(text, "user");
  input.value = "";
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

    if (data.reply) {
      addMsg(data.reply, "emi");
    }

    const mood = mapUiMood(data.snapshot);
    avatar.src = moodToImage[mood];
    updateEmiBackground(mood);


    const state = data.snapshot.state;

    chart.data.labels.push(step++);
    chart.data.datasets[0].data.push(state.valence);
    chart.data.datasets[1].data.push(state.arousal);
    chart.data.datasets[2].data.push(state.vulnerability);
    chart.data.datasets[3].data.push(state.tension);

    chart.update();
    updateStateBar(data.snapshot);


  } catch (err) {
    console.error(err);
    setOffline(true);
    avatar.src = moodToImage.idle;
    addMsg("⚠️ Emi is not reachable right now.", "emi");
  } finally {
    setThinking(false);
    if (document.activeElement !== input) {
      input.focus();
    }
  }
}

/* EVENT BINDINGS — THIS WAS MISSING */
send.onclick = sendMsg;

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !input.disabled) {
    sendMsg();
  }
});