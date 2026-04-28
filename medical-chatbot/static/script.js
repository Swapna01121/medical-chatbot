// static/script.js

document.addEventListener("DOMContentLoaded", () => {
  const chatForm = document.getElementById("chat-form");
  const userInput = document.getElementById("user-input");
  const chatBox = document.getElementById("chat-box");

  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault(); // Prevent default form submission

    const message = userInput.value.trim();
    if (!message) return; // Don't send empty messages

    // Display user's message in chat box
    addMessageToChatBox("user", message);

    // Clear the input field
    userInput.value = "";

    // Display a "typing" indicator
    addMessageToChatBox("bot", "typing...");

    try {
      // Send the message to the Flask backend
      const response = await fetch("/get", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: message }),
      });

      const data = await response.json();

      // Remove the "typing..." indicator
      removeLastBotMessage();

      // Display the bot's actual response
      addMessageToChatBox("bot", data.answer);
    } catch (error) {
      console.error("Error:", error);
      removeLastBotMessage();
      addMessageToChatBox(
        "bot",
        "Sorry, something went wrong. Please try again.",
      );
    }
  });

  function addMessageToChatBox(sender, message) {
    const messageElement = document.createElement("div");
    messageElement.classList.add("message", `${sender}-message`);

    // Simple "typing" animation
    if (message === "typing...") {
      messageElement.innerHTML =
        '<p><span class="dot">.</span><span class="dot">.</span><span class="dot">.</span></p>';
      messageElement.classList.add("typing");
    } else {
      messageElement.innerHTML = `<p>${message.replace(/\n/g, "<br>")}</p>`; // Replace newlines with <br>
    }

    chatBox.appendChild(messageElement);
    // Scroll to the bottom
    chatBox.scrollTop = chatBox.scrollHeight;
  }

  function removeLastBotMessage() {
    const lastMessage = chatBox.lastElementChild;
    if (lastMessage && lastMessage.classList.contains("bot-message")) {
      chatBox.removeChild(lastMessage);
    }
  }

  // Add CSS for typing animation
  const style = document.createElement("style");
  style.innerHTML = `
        .typing p {
            display: inline-block;
        }
        .typing .dot {
            opacity: 0;
            animation: blink 1.4s infinite;
        }
        .typing .dot:nth-child(2) {
            animation-delay: 0.2s;
        }
        .typing .dot:nth-child(3) {
            animation-delay: 0.4s;
        }
        @keyframes blink {
            0% { opacity: 0; }
            50% { opacity: 1; }
            100% { opacity: 0; }
        }
    `;
  document.head.appendChild(style);
});
