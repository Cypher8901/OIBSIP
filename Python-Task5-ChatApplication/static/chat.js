"use strict";
const username = document.querySelector(".chat-shell").dataset.username;
const messages = document.getElementById("messages");
const connection = document.getElementById("connection");
const form = document.getElementById("message-form");
const input = document.getElementById("message");
const send = document.getElementById("send");
const error = document.getElementById("error");
const seen = new Set();

function scrollDown() { messages.scrollTop = messages.scrollHeight; }

function addMessage(message) {
  if (seen.has(message.id)) return;
  seen.add(message.id);
  const row = document.createElement("article");
  row.className = "message" + (message.username === username ? " mine" : "");
  const meta = document.createElement("div");
  meta.className = "meta";
  const time = new Date(message.sent_at).toLocaleTimeString([], {
    hour: "2-digit", minute: "2-digit"
  });
  meta.textContent = "[" + time + "] " + message.username;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = message.body;
  row.append(meta, bubble);
  messages.appendChild(row);
  scrollDown();
}

function addNotice(text) {
  const notice = document.createElement("p");
  notice.className = "notice";
  notice.textContent = text;
  messages.appendChild(notice);
  scrollDown();
}

if (typeof io === "undefined") {
  error.textContent = "Socket.IO client did not load. Check internet access and reload.";
  connection.textContent = "Offline";
} else {
  const socket = io();
  socket.on("connect", () => {
    connection.textContent = "Connected";
    connection.classList.add("online");
    send.disabled = false;
    error.textContent = "";
  });
  socket.on("disconnect", () => {
    connection.textContent = "Disconnected";
    connection.classList.remove("online");
    send.disabled = true;
  });
  socket.on("connect_error", () => {
    error.textContent = "Connection failed. Check the server or sign in again.";
  });
  socket.on("history", (history) => {
    // Rebuild from the latest server history on connection/reconnection.
    messages.replaceChildren();
    seen.clear();
    history.forEach(addMessage);
  });
  socket.on("chat_message", addMessage);
  socket.on("presence", (data) => addNotice(data.message));
  socket.on("chat_error", (data) => { error.textContent = data.message; });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const body = input.value.trim();
    if (!body || !socket.connected) return;
    send.disabled = true;
    socket.timeout(5000).emit("chat_message", {body}, (err, result) => {
      send.disabled = !socket.connected;
      if (err || !result || !result.ok) {
        error.textContent = err ? "No server acknowledgement. Check the chat before retrying."
          : (result && result.error) || "Send failed.";
        return;
      }
      if (input.value.trim() === body) input.value = "";
      error.textContent = "";
      input.focus();
    });
  });
}
