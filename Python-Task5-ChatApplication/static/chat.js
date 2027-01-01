
"use strict";

// Get HTML elements
const username = document.querySelector(
    ".chat-shell"
).dataset.username;

const messages = document.getElementById("messages");
const connection = document.getElementById("connection");

const form = document.getElementById("message-form");
const input = document.getElementById("message");
const send = document.getElementById("send");
const error = document.getElementById("error");

const roomList = document.getElementById("rooms");
const roomTitle = document.getElementById("room-title");
const roomForm = document.getElementById("room-form");
const roomName = document.getElementById("room-name");
const create = document.getElementById("create-room");

const notification = document.getElementById(
    "notification"
);

const notificationText = document.getElementById(
    "notification-text"
);

// Application variables
const seen = new Set();

let currentRoom = "General";
let rooms = [];
let unread = 0;
let lastSender = "";
let lastRoom = "";
let ready = false;
let busy = false;


// Automatically scroll to latest message
function scrollDown() {
    messages.scrollTop = messages.scrollHeight;
}


// Display chat messages
function addMessage(message) {

    // Prevent duplicate messages
    if (seen.has(message.id)) {
        return false;
    }

    seen.add(message.id);

    const row = document.createElement("article");

    row.className = "message" +
        (message.username === username ? " mine" : "");

    // Message timestamp
    const meta = document.createElement("div");

    meta.className = "meta";

    const time = new Date(
        message.sent_at
    ).toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });

    meta.textContent =
        "[" + time + "] " + message.username;

    // Message bubble
    const bubble = document.createElement("div");

    bubble.className = "bubble";

    bubble.textContent = message.body;

    row.append(meta, bubble);

    messages.appendChild(row);

    scrollDown();

    return true;
}


// Display join and leave notices
function addNotice(text) {

    const notice = document.createElement("p");

    notice.className = "notice";
    notice.textContent = text;

    messages.appendChild(notice);

    scrollDown();
}


// Update browser tab title
function updateTitle() {

    document.title =
        (unread ? "(" + unread + ") " : "") +
        currentRoom +
        " | Orbit Chat";
}


// Display new message notification
function notify(message) {

    // Do not notify for own messages
    if (message.username === username) {
        return;
    }

    // No notification when window is focused
    if (!document.hidden && document.hasFocus()) {
        return;
    }

    unread += 1;

    lastSender = message.username;
    lastRoom = message.room;

    notificationText.textContent =
        unread +
        " new message(s) while away. Latest: " +
        lastSender +
        " in #" +
        lastRoom;

    notification.hidden = false;

    updateTitle();
}


// Dismiss notification
document.getElementById(
    "dismiss-notification"
).addEventListener("click", () => {

    unread = 0;

    notification.hidden = true;

    updateTitle();
});


// Emoji buttons
document.querySelectorAll(
    "[data-emoji]"
).forEach(button => {

    button.addEventListener("click", () => {

        const code = button.dataset.emoji;

        const start =
            input.selectionStart ?? input.value.length;

        const end =
            input.selectionEnd ?? start;

        if (
            input.value.length -
            (end - start) +
            code.length <= input.maxLength
        ) {

            input.setRangeText(
                code,
                start,
                end,
                "end"
            );

            input.focus();
        }
    });
});


// Check Socket.IO availability
if (typeof io === "undefined") {

    error.textContent =
        "Socket.IO client did not load. " +
        "Check internet access and reload.";

    connection.textContent = "Offline";

} else {

    // Connect to Flask-SocketIO server
    const socket = io({
        auth: {
            room: currentRoom
        }
    });


    // Display available chat rooms
    function renderRooms() {

        roomList.replaceChildren();

        rooms.forEach(room => {

            const button =
                document.createElement("button");

            button.type = "button";

            button.textContent = "# " + room;

            button.className =
                room === currentRoom ? "active" : "";

            button.setAttribute(
                "aria-pressed",
                String(room === currentRoom)
            );

            button.disabled =
                !ready ||
                busy ||
                room === currentRoom;

            button.addEventListener("click", () => {

                changeRoom("join_room", room);

            });

            roomList.appendChild(button);
        });
    }


    // Enable or disable controls
    function controls() {

        send.disabled =
            !socket.connected || !ready || busy;

        create.disabled =
            !socket.connected || !ready || busy;

        renderRooms();
    }


    // Create or join chat room
    function changeRoom(event, room) {

        if (!ready || busy || !socket.connected) {
            return;
        }

        busy = true;

        controls();

        error.textContent = "";

        socket.timeout(5000).emit(
            event,
            { room },
            (err, result) => {

                busy = false;

                controls();

                if (err || !result || !result.ok) {

                    error.textContent = err
                        ? "Room request timed out."
                        : (result && result.error) ||
                          "Room request failed.";

                    return;
                }

                if (event === "create_room") {
                    roomName.value = "";
                }

                input.focus();
            }
        );
    }


    // Connection successful
    socket.on("connect", () => {

        connection.textContent = "Connected";

        connection.classList.add("online");

        error.textContent = "";

        controls();
    });


    // Connection disconnected
    socket.on("disconnect", () => {

        ready = false;
        busy = false;

        connection.textContent = "Disconnected";

        connection.classList.remove("online");

        controls();
    });


    // Connection error
    socket.on("connect_error", () => {

        error.textContent =
            "Connection failed. Check the server " +
            "or sign in again.";
    });


    // Receive updated room list
    socket.on("rooms", data => {

        rooms = data;

        renderRooms();
    });


    // Receive room-specific message history
    socket.on("room_state", state => {

        currentRoom = state.room;

        socket.auth = {
            room: currentRoom
        };

        roomTitle.textContent =
            "# " + currentRoom;

        messages.replaceChildren();

        seen.clear();

        state.history.forEach(addMessage);

        ready = true;

        updateTitle();

        controls();
    });


    // Receive real-time messages
    socket.on("chat_message", message => {

        if (
            message.room === currentRoom &&
            addMessage(message)
        ) {

            notify(message);
        }
    });


    // Receive join and leave notifications
    socket.on("presence", data => {

        if (data.room === currentRoom) {

            addNotice(data.message);
        }
    });


    // Create room form
    roomForm.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            const name = roomName.value.trim();

            if (name) {

                changeRoom(
                    "create_room",
                    name
                );
            }
        }
    );


    // Send message form
    form.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            const body = input.value.trim();

            if (
                !body ||
                !ready ||
                busy ||
                !socket.connected
            ) {
                return;
            }

            busy = true;

            controls();

            socket.timeout(5000).emit(
                "chat_message",
                {
                    body,
                    room: currentRoom
                },
                (err, result) => {

                    busy = false;

                    controls();

                    if (
                        err ||
                        !result ||
                        !result.ok
                    ) {

                        error.textContent = err
                            ? "No server acknowledgement. " +
                              "Check the chat before retrying."
                            : (result && result.error) ||
                              "Send failed.";

                        return;
                    }

                    if (input.value.trim() === body) {

                        input.value = "";
                    }

                    error.textContent = "";

                    input.focus();
                }
            );
        }
    );
}
