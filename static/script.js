const chatWindow = document.getElementById("chatWindow");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const typingIndicator = document.getElementById("typingIndicator");
const resetBtn = document.getElementById("resetBtn");

function appendMessage(text, role) {
  const msgEl = document.createElement("div");
  msgEl.className = `msg ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  msgEl.appendChild(bubble);
  chatWindow.appendChild(msgEl);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function setLoading(isLoading) {
  sendBtn.disabled = isLoading;
  typingIndicator.classList.toggle("hidden", !isLoading);
  if (isLoading) {
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }
}

async function sendMessage(text) {
  appendMessage(text, "user");
  messageInput.value = "";
  setLoading(true);

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();

    if (!res.ok) {
      appendMessage(data.error || "Terjadi kesalahan. Silakan coba lagi.", "error");
    } else {
      appendMessage(data.reply, "bot");
    }
  } catch (err) {
    appendMessage("Tidak dapat terhubung ke server. Periksa koneksi Anda.", "error");
  } finally {
    setLoading(false);
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;
  sendMessage(text);
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    sendMessage(chip.dataset.text);
  });
});

resetBtn.addEventListener("click", async () => {
  try {
    await fetch("/api/reset", { method: "POST" });
    chatWindow.innerHTML = "";
    appendMessage(
      "Percakapan baru telah dimulai. Ada yang dapat saya bantu mengenai menu, reservasi, atau layanan kami?",
      "bot"
    );
  } catch (err) {
    appendMessage("Gagal mereset percakapan. Silakan coba lagi.", "error");
  }
});
