const input = document.getElementById("input");
const send = document.getElementById("send");
const messages = document.getElementById("messages");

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

  const data = await res.json();
  if (data.reply) {
    addMsg("Emi: " + data.reply, "emi");
  }
}

send.onclick = sendMsg;
input.addEventListener("keydown", e => {
  if (e.key === "Enter") sendMsg();
});
