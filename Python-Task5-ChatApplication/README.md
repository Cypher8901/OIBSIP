# Task 5 - Advanced Chat Application (Orbit Chat)

Oasis Infobyte | Python Programming Internship | Kush Suthar

## Overview
A local browser-based chat application built with Flask, Flask-SocketIO and SQLite.
This is the Day 9 core implementation, not the final Advanced-tier submission.

## Features implemented
- Username/password registration and login with hashed passwords.
- Authenticated Socket.IO connections and logout.
- Real-time two-way messaging in the General room.
- Local timestamps and connection/disconnection notices.
- SQLite message history (latest 100 messages loaded on connection).
- Input validation and safe plain-text rendering.

## Installation
From this project folder with the existing Python virtual environment active:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in two separate browser profiles (normal and private).
Register two different test users and exchange messages.
The web client uses the Socket.IO 4.7.5 CDN, so internet access is needed to load it.

## Tests
```powershell
python -m unittest discover -s tests -v
```

## Structure
- app.py: HTTP routes, authentication, Socket.IO server and event handlers
- database.py: SQLite operations
- templates/: authentication and chat pages
- static/: CSS and browser Socket.IO client script
- tests/: automated integration tests
- screenshots/: disposable demo screenshots

## Security and limitations
Passwords are hashed using Werkzeug, not stored in plaintext.
Chat messages and usernames are stored in the local chat.db SQLite database in plaintext.
There is no end-to-end encryption, and localhost uses HTTP rather than TLS.
This is a local learning application only: do not expose the development server to the internet.
The session signing secret and active logins are regenerated when the server restarts.
No production account recovery, rate limiting, moderation or database encryption is provided.
Do not commit chat.db or real account credentials. Use disposable test accounts.
A browser tab disconnected unexpectedly may take a heartbeat timeout before the server detects it.

## Next steps
Multiple named rooms, emoji shortcode conversion, background-window notifications, additional testing and final documentation.

## Status
In Progress — core implementation.
