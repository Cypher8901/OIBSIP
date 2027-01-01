
import re
import secrets
import sqlite3
from pathlib import Path
from threading import RLock

from flask import (
    Flask, abort, redirect, render_template,
    request, session, url_for
)

from flask_socketio import (
    SocketIO, emit, join_room,
    leave_room, disconnect
)

from database import (
    init_db,
    register_user,
    authenticate_user,
    save_message,
    get_messages,
    list_rooms,
    create_room,
    find_room
)


# Emoji shortcode dictionary
EMOJIS = {
    "smile": "😄",
    "heart": "❤️",
    "thumbs_up": "👍",
    "laugh": "😂",
    "fire": "🔥",
    "wave": "👋",
    "sad": "😢",
    "party": "🎉",
    "cool": "😎"
}


# Convert emoji shortcodes
def expand_emojis(body):
    return re.sub(
        r":([a-z_]+):",
        lambda match: EMOJIS.get(
            match[1], match[0]
        ),
        body
    )


# Generate internal room identifier
def channel(room):
    return "chat:" + room


# Create Flask application
def create_app(db_path=None):

    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16384
    )

    db_path = db_path or Path(
        __file__
    ).with_name("chat.db")

    init_db(db_path)

    socketio = SocketIO(
        app,
        async_mode="threading",
        max_http_buffer_size=16384
    )

    lock = RLock()

    active_sessions = {}
    clients = {}

    # Get currently authenticated user
    def current_user():
        with lock:
            return active_sessions.get(
                session.get("login_token")
            )

    # Generate CSRF protection token
    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = (
                secrets.token_urlsafe(32)
            )

        return session["csrf_token"]

    # Validate form token
    def verify_csrf():
        token = request.form.get(
            "csrf_token", ""
        )

        expected = session.get(
            "csrf_token", ""
        )

        if not expected or not secrets.compare_digest(
            token, expected
        ):
            abort(
                400,
                "Invalid form token. Reload the page."
            )

    # Revoke user session
    def revoke_session():

        token = session.get("login_token")

        with lock:
            active_sessions.pop(token, None)

            sids = [
                sid
                for sid, info in clients.items()
                if info[0] == token
            ]

        for sid in sids:
            socketio.server.disconnect(
                sid, namespace="/"
            )

        session.clear()

    # Home page
    @app.route("/")
    def index():

        if current_user():
            return redirect(url_for("chat"))

        return redirect(url_for("login"))

    # Registration page
    @app.route(
        "/register",
        methods=["GET", "POST"]
    )
    def register():

        if current_user():
            return redirect(url_for("chat"))

        error = None

        if request.method == "POST":

            verify_csrf()

            username = request.form.get(
                "username", ""
            ).strip()

            password = request.form.get(
                "password", ""
            )

            if not re.fullmatch(
                r"[A-Za-z0-9_]{3,24}",
                username
            ):
                error = (
                    "Use 3-24 letters, numbers "
                    "or underscores."
                )

            elif not 8 <= len(password) <= 128:
                error = (
                    "Password must be "
                    "8-128 characters."
                )

            else:
                try:
                    if register_user(
                        db_path,
                        username,
                        password
                    ):
                        return redirect(
                            url_for(
                                "login",
                                registered=1
                            )
                        )

                    error = (
                        "Username already exists."
                    )

                except sqlite3.Error:
                    error = (
                        "Database unavailable. "
                        "Please try again."
                    )

        return render_template(
            "auth.html",
            mode="Register",
            error=error,
            csrf=csrf_token(),
            registered=False
        )

    # Login page
    @app.route(
        "/login",
        methods=["GET", "POST"]
    )
    def login():

        if current_user():
            return redirect(url_for("chat"))

        error = None

        if request.method == "POST":

            verify_csrf()

            username = request.form.get(
                "username", ""
            ).strip()

            password = request.form.get(
                "password", ""
            )

            try:
                name = (
                    authenticate_user(
                        db_path,
                        username,
                        password
                    )
                    if len(password) <= 128
                    else None
                )

            except sqlite3.Error:
                name = None
                error = "Database unavailable."

            if name:

                revoke_session()

                token = secrets.token_urlsafe(32)

                with lock:
                    active_sessions[token] = name

                session["login_token"] = token

                return redirect(url_for("chat"))

            if not error:
                error = (
                    "Invalid username or password."
                )

        return render_template(
            "auth.html",
            mode="Login",
            error=error,
            csrf=csrf_token(),
            registered=(
                request.args.get("registered") == "1"
            )
        )

    # Chat dashboard
    @app.route("/chat")
    def chat():

        name = current_user()

        if not name:
            return redirect(url_for("login"))

        return render_template(
            "chat.html",
            username=name,
            csrf=csrf_token()
        )

    # Logout
    @app.post("/logout")
    def logout():

        verify_csrf()
        revoke_session()

        return redirect(url_for("login"))

    # Verify authenticated socket client
    def authenticated_client():

        info = clients.get(request.sid)

        if (
            not info
            or active_sessions.get(info[0]) != info[1]
        ):
            disconnect()
            return None

        return info

    # Switch between chat rooms
    def switch_room(info, room):

        token, name, old_room = info

        history = get_messages(
            db_path, room
        )

        if old_room != room:

            if old_room:

                leave_room(channel(old_room))

                emit(
                    "presence",
                    {
                        "room": old_room,
                        "message": (
                            f"{name} left the room."
                        )
                    },
                    to=channel(old_room)
                )

            join_room(channel(room))

            clients[request.sid] = (
                token,
                name,
                room
            )

        # Send room-specific message history
        emit(
            "room_state",
            {
                "room": room,
                "history": history
            }
        )

        # Notify other room members
        if old_room != room:

            emit(
                "presence",
                {
                    "room": room,
                    "message": (
                        f"{name} joined the room."
                    )
                },
                to=channel(room),
                include_self=False
            )

    # Connect new client
    @socketio.on("connect")
    def connected(auth=None):

        with lock:

            name = current_user()

            if not name:
                return False

            try:

                rooms = list_rooms(db_path)

                preferred = (
                    auth.get("room")
                    if isinstance(auth, dict)
                    else None
                )

                room = (
                    find_room(db_path, preferred)
                    if isinstance(preferred, str)
                    else None
                )

                clients[request.sid] = (
                    session.get("login_token"),
                    name,
                    None
                )

                emit("rooms", rooms)

                switch_room(
                    clients[request.sid],
                    room or "General"
                )

            except sqlite3.Error:

                clients.pop(request.sid, None)

                return False

    # Join an existing room
    @socketio.on("join_room")
    def handle_join(data):

        with lock:

            info = authenticated_client()

            if not info:
                return {
                    "ok": False,
                    "error": "Please sign in again."
                }

            room = (
                data.get("room")
                if isinstance(data, dict)
                else None
            )

            if (
                not isinstance(room, str)
                or len(room) > 30
            ):
                return {
                    "ok": False,
                    "error": "Invalid room."
                }

            try:

                canonical = find_room(
                    db_path,
                    room.strip()
                )

                if not canonical:
                    return {
                        "ok": False,
                        "error": "Room not found."
                    }

                switch_room(info, canonical)

            except sqlite3.Error:

                return {
                    "ok": False,
                    "error": "Unable to load room."
                }

            return {"ok": True}

    # Create a new room
    @socketio.on("create_room")
    def handle_create(data):

        with lock:

            info = authenticated_client()

            if not info:
                return {
                    "ok": False,
                    "error": "Please sign in again."
                }

            name = (
                data.get("room")
                if isinstance(data, dict)
                else None
            )

            if (
                not isinstance(name, str)
                or not re.fullmatch(
                    r"[A-Za-z0-9][A-Za-z0-9 _-]{1,29}",
                    name.strip()
                )
            ):
                return {
                    "ok": False,
                    "error": (
                        "Use 2-30 letters, numbers, "
                        "spaces, underscores or hyphens."
                    )
                }

            name = name.strip()

            try:

                if not create_room(db_path, name):

                    return {
                        "ok": False,
                        "error": "Room already exists."
                    }

                # Update room list for all clients
                socketio.emit(
                    "rooms",
                    list_rooms(db_path)
                )

                # Automatically join the new room
                switch_room(info, name)

            except sqlite3.Error:

                return {
                    "ok": False,
                    "error": (
                        "Unable to create or open room."
                    )
                }

            return {"ok": True}

    # Receive and broadcast messages
    @socketio.on("chat_message")
    def chat_message(data):

        with lock:

            info = authenticated_client()

            if not info:
                return {
                    "ok": False,
                    "error": "Please sign in again."
                }

            _, name, room = info

            if (
                not isinstance(data, dict)
                or data.get("room") != room
            ):
                return {
                    "ok": False,
                    "error": "Room changed. Try again."
                }

            body = data.get("body")

            # Validate message
            if (
                not isinstance(body, str)
                or not 1 <= len(body.strip()) <= 1000
            ):
                return {
                    "ok": False,
                    "error": (
                        "Enter a message of "
                        "1-1000 characters."
                    )
                }

            # Convert emoji shortcodes
            body = expand_emojis(body.strip())

            # Store message in SQLite
            try:

                message = save_message(
                    db_path,
                    name,
                    body,
                    room
                )

            except sqlite3.Error:

                return {
                    "ok": False,
                    "error": (
                        "Could not save your message."
                    )
                }

            # Broadcast only to the selected room
            emit(
                "chat_message",
                message,
                to=channel(room)
            )

            return {"ok": True}

    # Disconnect client
    @socketio.on("disconnect")
    def disconnected(reason=None):

        with lock:

            info = clients.pop(
                request.sid, None
            )

            if info and info[2]:

                emit(
                    "presence",
                    {
                        "room": info[2],
                        "message": (
                            f"{info[1]} left the room."
                        )
                    },
                    to=channel(info[2]),
                    include_self=False
                )

    return app, socketio


# Run application
if __name__ == "__main__":

    app, socketio = create_app()

    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=False,
        allow_unsafe_werkzeug=True
    )
