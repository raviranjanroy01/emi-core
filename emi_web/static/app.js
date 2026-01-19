const input = document.getElementById("input");
const send = document.getElementById("send");
const messages = document.getElementById("messages");
const avatar = document.getElementById("avatar");

const moodToImage = {
  idle: "/static/assets/emi_idle.png",
  happy: "/static/assets/emi_happy.png",
  thinking: "/static/assets/emi_thinking.png",
  angry: "/static/assets/emi_angry.png",
  sad: "/static/assets/emi_crying.png",
  sleeping: "/static/assets/emi_sleeping.png"
};

const vizBtn = document.getElementById("toggleViz");
const vizContainer = document.getElementById("viz-container");
const ctx = document.getElementById("vizChart").getContext("2d");

let step = 0;

const chart = new Chart(ctx, {
  type: "line",
  data: {
    labels: [],
    datasets: [
      { label: "Valence", data: [], borderColor: "red" },
      { label: "Arousal", data: [], borderColor: "orange" },
      { label: "Vulnerability", data: [], borderColor: "blue" },
      { label: "Tension", data: [], borderColor: "purple" }
    ]
  },
  options: {
    responsive: true,
    scales: {
      y: { min: -1, max: 1 }
    }
  }
});

vizBtn.onclick = () => {
  const isHidden = vizPanel.hasAttribute("hidden");
  if (isHidden) {
    vizPanel.removeAttribute("hidden");
    vizBtn.textContent = "Hide Visualizer";
  } else {
    vizPanel.setAttribute("hidden", "");
    vizBtn.textContent = "Show Visualizer";
  }
};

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

function addMsg(text, cls) {
  const div = document.createElement("div");
  div.className = `msg ${cls}`;
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMsg() {
  const text = input.value.trim();
  if (!text) return;

  addMsg("You: " + text, "user");
  input.value = "";

  const res = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text })
  });

  const data = await res.json();   // ✅ data defined HERE

  if (data.reply) {
    addMsg("Emi: " + data.reply, "emi");
  }

  const mood = mapUiMood(data.snapshot);   // ✅ safe now
  avatar.src = moodToImage[mood];

  const state = data.snapshot.state;

  chart.data.labels.push(step++);
  chart.data.datasets[0].data.push(state.valence);
  chart.data.datasets[1].data.push(state.arousal);
  chart.data.datasets[2].data.push(state.vulnerability);
  chart.data.datasets[3].data.push(state.tension);

  chart.update();

}

send.onclick = sendMsg;
input.addEventListener("keydown", e => {
  if (e.key === "Enter") sendMsg();
});
