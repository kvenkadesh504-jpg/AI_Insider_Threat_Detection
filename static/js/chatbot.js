document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const chatWindow = document.getElementById("chatWindow");
  if (!form) return;

  function addBubble(text, cls) {
    const div = document.createElement("div");
    div.className = `chat-bubble ${cls}`;
    div.textContent = text;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  form.addEventListener("submit", async function (e) {
    e.preventDefault();
    const question = input.value.trim();
    if (!question) return;

    addBubble(question, "user");
    input.value = "";
    input.disabled = true;

    const thinking = document.createElement("div");
    thinking.className = "chat-bubble bot";
    thinking.textContent = "Thinking...";
    chatWindow.appendChild(thinking);
    chatWindow.scrollTop = chatWindow.scrollHeight;

    try {
      const res = await fetch("/chatbot/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      thinking.remove();

      if (!res.ok || data.error) {
        addBubble(data.error || "Something went wrong.", "error");
      } else {
        addBubble(data.answer, "bot");
      }
    } catch (err) {
      thinking.remove();
      addBubble("Network error: could not reach the AI assistant.", "error");
    } finally {
      input.disabled = false;
      input.focus();
    }
  });
});
