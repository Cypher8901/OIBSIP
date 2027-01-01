
# Advanced Chat Application - Orbit Chat

## Oasis Infobyte Python Programming Internship

- Task: 5
- Developer: Kush Suthar
- Project: Orbit Chat
- Level: Advanced

## Project Overview

Orbit Chat is a real-time web-based chat application
developed using Python, Flask, Flask-SocketIO and SQLite.

The application allows users to register, log in, create
and join multiple chat rooms, exchange messages in real
time and retrieve previous conversations.

It also supports emoji shortcode conversion and
background-window message notifications.

## Features

- User registration and login
- Secure password hashing
- Real-time bidirectional messaging
- Multiple named chat rooms
- Create and join chat rooms
- Room-specific message history
- SQLite database storage
- Message timestamps
- Emoji shortcode conversion
- In-app message notifications
- Unread message count
- User joining and disconnection notices
- Input validation
- Responsive web interface
- Automated testing

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| Flask-SocketIO | Real-time communication |
| SQLite | Database management |
| HTML | Webpage structure |
| CSS | User interface design |
| JavaScript | Client-side functionality |
| Werkzeug | Password hashing |
| unittest | Automated testing |
| Git and GitHub | Version control |

## Project Structure

    Python-Task5-ChatApplication/
    |
    |-- static/
    |   |-- chat.js
    |   |-- style.css
    |
    |-- templates/
    |   |-- auth.html
    |   |-- chat.html
    |
    |-- tests/
    |   |-- test_chat.py
    |
    |-- screenshots/
    |-- app.py
    |-- database.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore

## Installation

Install the required Python packages:

    python -m pip install -r requirements.txt

## Running the Application

Start the Flask server:

    python app.py

Open the following address in a web browser:

http://127.0.0.1:5000

Open a normal browser window and an Incognito
window to test communication between two users.

Internet access is required to load the Socket.IO
JavaScript client from its CDN.

## How the Application Works

1. Users register and log in.
2. User credentials are authenticated.
3. Flask-SocketIO establishes a real-time connection.
4. Users create or join a chat room.
5. Messages are received and validated by the server.
6. Emoji shortcodes are converted into emojis.
7. Messages are stored in SQLite.
8. Messages are broadcast to users in the same room.
9. Room history is retrieved when users join a room.
10. Notifications appear for incoming messages when
    the chat window is unfocused.

## Emoji Support

| Shortcode | Emoji |
|---|---|
| :smile: | 😄 |
| :heart: | ❤️ |
| :thumbs_up: | 👍 |
| :laugh: | 😂 |
| :fire: | 🔥 |
| :wave: | 👋 |
| :sad: | 😢 |
| :party: | 🎉 |
| :cool: | 😎 |

## Database Management

The application uses three SQLite tables:

- Users: Stores usernames and hashed passwords.
- Rooms: Stores available chat room names.
- Messages: Stores usernames, rooms, messages
  and timestamps.

The local chat.db file is automatically created
when the application starts.

The latest 100 messages are loaded when a user
joins a room.

The database is excluded from GitHub to protect
local account information and conversations.

## Security and Limitations

User passwords are stored as hashes using Werkzeug.

Chat messages are stored in plaintext in SQLite.
The application does not provide end-to-end encryption.

All rooms are public to registered users.

Notifications are displayed inside the application
and in the browser tab title for incoming messages
in the currently joined room while connected.

The application is intended for local development
and educational demonstrations, not production deployment.

## Testing

The application includes 11 automated test cases.

Run the tests using:

    python -m unittest discover -s tests -v

Test coverage includes:

- Registration and password hashing
- Duplicate registration and invalid login
- Unauthorized connection rejection
- Real-time two-way communication
- Message validation
- Logout and disconnection
- Room creation and isolation
- Room name validation
- Emoji conversion
- Database persistence
- Compatibility with existing databases

## Screenshots

### Registration

![Registration](screenshots/registration.png)

### Login

![Login](screenshots/login.png)

### Chat Dashboard

![Chat Dashboard](screenshots/chat_dashboard.png)

### Multiple Chat Rooms

![Multiple Rooms](screenshots/multiple_rooms.png)

### Real-Time Messaging

![Real-Time Messaging](screenshots/realtime_messaging.png)

### Emoji Conversion

![Emoji Conversion](screenshots/emoji_conversion.png)

### Message History

![Message History](screenshots/message_history.png)

### Message Notifications

![Notifications](screenshots/message_notification.png)

### User Disconnection

![Disconnection](screenshots/user_disconnection.png)

### Automated Testing

![Automated Testing](screenshots/automated_tests.png)

## Future Enhancements

- Private messaging
- File and image sharing
- Online user list
- Typing indicators
- End-to-end encryption
- Production deployment

## Acknowledgement

This project was developed as part of the Oasis
Infobyte Python Programming Internship.

Developed by Kush Suthar.
