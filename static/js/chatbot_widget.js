/**
 * Floating AI Security Assistant Widget
 * Retains chat history across page navigation via sessionStorage,
 * provides quick suggestion chips, and works on every page.
 */

(function () {
  'use strict';

  function initChatbotWidget() {
    const fabBtn = document.getElementById("aiChatFab");
    const chatModal = document.getElementById("aiChatModal");
    const closeBtn = document.getElementById("aiChatClose");
    const minimizeBtn = document.getElementById("aiChatMinimize");
    const clearBtn = document.getElementById("aiChatClear");
    const form = document.getElementById("aiChatWidgetForm");
    const input = document.getElementById("aiChatWidgetInput");
    const chatBody = document.getElementById("aiChatWidgetBody");
    const chips = document.querySelectorAll(".ai-prompt-chip");
    const unreadBadge = document.getElementById("aiChatBadge");

    if (!fabBtn || !chatModal) return;

    const STORAGE_KEY = "ai_soc_chat_history";

    // Load saved conversation
    function loadSavedChat() {
      try {
        const saved = sessionStorage.getItem(STORAGE_KEY);
        if (saved) {
          const messages = JSON.parse(saved);
          chatBody.innerHTML = "";
          messages.forEach(msg => {
            appendBubble(msg.text, msg.type, false);
          });
          scrollToBottom();
        }
      } catch (e) {
        console.error("Could not load chat history", e);
      }
    }

    function saveMessage(text, type) {
      try {
        let history = [];
        const saved = sessionStorage.getItem(STORAGE_KEY);
        if (saved) history = JSON.parse(saved);
        history.push({ text, type, time: new Date().toISOString() });
        // Keep last 30 messages
        if (history.length > 30) history = history.slice(-30);
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(history));
      } catch (e) {}
    }

    function scrollToBottom() {
      if (chatBody) {
        chatBody.scrollTop = chatBody.scrollHeight;
      }
    }

    function appendBubble(text, type, shouldSave = true) {
      const bubble = document.createElement("div");
      bubble.className = `ai-chat-bubble ai-bubble-${type}`;
      
      const content = document.createElement("div");
      content.className = "ai-bubble-content";
      content.textContent = text;
      bubble.appendChild(content);

      chatBody.appendChild(bubble);
      scrollToBottom();

      if (shouldSave) {
        saveMessage(text, type);
      }
      return bubble;
    }

    function toggleChat(open) {
      const isOpen = typeof open === "boolean" ? open : !chatModal.classList.contains("active");
      if (isOpen) {
        chatModal.classList.add("active");
        fabBtn.classList.add("active");
        if (unreadBadge) unreadBadge.style.display = "none";
        setTimeout(() => input && input.focus(), 250);
        scrollToBottom();
      } else {
        chatModal.classList.remove("active");
        fabBtn.classList.remove("active");
      }
    }

    fabBtn.addEventListener("click", () => toggleChat());
    if (closeBtn) closeBtn.addEventListener("click", () => toggleChat(false));
    if (minimizeBtn) minimizeBtn.addEventListener("click", () => toggleChat(false));

    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        sessionStorage.removeItem(STORAGE_KEY);
        chatBody.innerHTML = `
          <div class="ai-chat-bubble ai-bubble-bot">
            <div class="ai-bubble-content">
              👋 <strong>AI Copilot Ready.</strong> Ask me anything about risk scores, blocked users, or recent incident metrics.
            </div>
          </div>
        `;
      });
    }

    // Quick Prompt Chips
    chips.forEach(chip => {
      chip.addEventListener("click", function () {
        const promptText = this.getAttribute("data-prompt") || this.textContent.trim();
        if (promptText && input) {
          input.value = promptText;
          sendMessage(promptText);
        }
      });
    });

    async function sendMessage(question) {
      if (!question) return;

      appendBubble(question, "user");
      if (input) {
        input.value = "";
        input.disabled = true;
      }

      // Typing indicator
      const typing = document.createElement("div");
      typing.className = "ai-chat-bubble ai-bubble-bot ai-typing-indicator";
      typing.innerHTML = `
        <div class="ai-bubble-content">
          <span class="ai-dot"></span><span class="ai-dot"></span><span class="ai-dot"></span>
          <span class="ms-2 small text-muted">Analyzing system database...</span>
        </div>
      `;
      chatBody.appendChild(typing);
      scrollToBottom();

      try {
        const res = await fetch("/chatbot/api/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question }),
        });

        typing.remove();

        if (res.status === 401 || res.status === 403) {
          appendBubble("🔒 Please log in with an authorized account to access live security intelligence.", "bot");
          return;
        }

        const data = await res.json();
        if (!res.ok || data.error) {
          appendBubble(data.error || "Unable to process request at this moment.", "bot");
        } else {
          appendBubble(data.answer || "No response received.", "bot");
        }
      } catch (err) {
        typing.remove();
        appendBubble("⚠️ Network connection error. Could not reach security backend.", "bot");
      } finally {
        if (input) {
          input.disabled = false;
          input.focus();
        }
        scrollToBottom();
      }
    }

    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        const question = input.value.trim();
        if (question) {
          sendMessage(question);
        }
      });
    }

    // Initialize state
    loadSavedChat();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initChatbotWidget);
  } else {
    initChatbotWidget();
  }
})();
