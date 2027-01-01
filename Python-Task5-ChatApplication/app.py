"""Day 9: local Flask-SocketIO chat server."""
import re
import secrets
import sqlite3
from pathlib import Path
from threading import RLock

from flask import Flask, abort, redirect, render_template, request, session, url_for
from flask_socketio import SocketIO, emit, join_room, disconnect

from database import init_db, register_user, authenticate_user, save_message, get_messages


def create_app(db_path=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16_384,
    )
    db_path = db_path or Path(__file__).with_name("chat.db")
    init_db(db_path)
    socketio = SocketIO(app, async_mode="threading", max_http_buffer_size=16_384)
    lock = RLock()
    active_sessions = {}
    clients = {}

    def current_user():
        with lock:
            return active_sessions.get(session.get("login_token"))

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return session["csrf_token"]

    def verify_csrf():
        token = request.form.get("csrf_token", "")
        expected = session.get("csrf_token", "")
        if not expected or not secrets.compare_digest(token, expected):
            abort(400, "Invalid form token. Reload the page.")

    def revoke_session():
        token = session.get("login_token")
        with lock:
            active_sessions.pop(token, None)
            sids = [sid for sid, info in clients.items() if info[0] == token]
        for sid in sids:
            socketio.server.disconnect(sid, namespace="/")
        session.clear()

    @app.route("/")
    def index():
        return redirect(url_for("chat" if current_user() else "login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user():
            return redirect(url_for("chat"))
        error = None
        if request.method == "POST":
            verify_csrf()
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            if not re.fullmatch(r"[A-Za-z0-9_]{3,24}", username):
                error = "Use 3–24 letters, numbers or underscores for your username."
            elif not 8 <= len(password) <= 128:
                error = "Password must be 8–128 characters."
            else:
                try:
                    if register_user(db_path, username, password):
                        return redirect(url_for("login", registered=1))
                    error = "Username already exists."
                except sqlite3.Error:
                    error = "Database unavailable. Please try again."
        return render_template("auth.html", mode="Register", error=error,
                               csrf=csrf_token(), registered=False)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user():
            return redirect(url_for("chat"))
        error = None
        if request.method == "POST":
            verify_csrf()
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            try:
                name = authenticate_user(db_path, username, password) if len(password) <= 128 else None
            except sqlite3.Error:
                name = None
                error = "Database unavailable. Please try again."
            if name:
                revoke_session()
                token = secrets.token_urlsafe(32)
                with lock:
                    active_sessions[token] = name
                session["login_token"] = token
                return redirect(url_for("chat"))
            if not error:
                error = "Invalid username or password."
        return render_template("auth.html", mode="Login", error=error,
                               csrf=csrf_token(), registered=request.args.get("registered") == "1")

    @app.route("/chat")
    def chat():
        name = current_user()
        if not name:
            return redirect(url_for("login"))
        return render_template("chat.html", username=name, csrf=csrf_token())

    @app.post("/logout")
    def logout():
        verify_csrf()
        revoke_session()
        return redirect(url_for("login"))

    @socketio.on("connect")
    def connected(auth=None):
        with lock:
            name = current_user()
            if not name:
                return False
            clients[request.sid] = (session.get("login_token"), name)
            join_room("General")
            try:
                emit("history", get_messages(db_path))
            except sqlite3.Error:
                emit("chat_error", {"message": "Unable to load message history."})
            emit("presence", {"message": f"{name} joined the chat."},
                 to="General", include_self=False)

    @socketio.on("chat_message")
    def chat_message(data):
        with lock:
            name = current_user()
            if not name or request.sid not in clients:
                disconnect()
                return {"ok": False, "error": "Please sign in again."}
            body = data.get("body") if isinstance(data, dict) else None
            if not isinstance(body, str) or not 1 <= len(body.strip()) <= 1000:
                return {"ok": False, "error": "Enter a message of 1–1000 characters."}
            try:
                message = save_message(db_path, name, body.strip())
            except sqlite3.Error:
                return {"ok": False, "error": "Could not save your message. Try again."}
            emit("chat_message", message, to="General")
            return {"ok": True}

    @socketio.on("disconnect")
    def disconnected(reason=None):
        with lock:
            info = clients.pop(request.sid, None)
            if info:
                emit("presence", {"message": f"{info[1]} left the chat."},
                     to="General", include_self=False)

    return app, socketio


if __name__ == "__main__":
    app, socketio = create_app()
    # Local development only — do not expose this server to the internet.
    socketio.run(app, host="127.0.0.1", port=5000,
                 debug=False, allow_unsafe_werkzeug=True)
