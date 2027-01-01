
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app

from database import (
    database,
    init_db,
    list_rooms,
    get_messages
)


class ChatTests(unittest.TestCase):

    # Create temporary test database
    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.path = Path(
            self.temp.name
        ) / "test.db"

        self.app, self.socketio = create_app(
            self.path
        )

        self.app.config["TESTING"] = True

        self.addCleanup(self.temp.cleanup)


    # Submit form with CSRF token
    def post(self, client, url, **fields):

        with client.session_transaction() as session:

            token = session["csrf_token"]

        return client.post(
            url,
            data={
                **fields,
                "csrf_token": token
            }
        )


    # Register and login test user
    def login(self, name):

        client = self.app.test_client()

        client.get("/register")

        response = self.post(
            client,
            "/register",
            username=name,
            password="DemoOnly123!"
        )

        self.assertEqual(
            response.status_code, 302
        )

        client.get("/login")

        response = self.post(
            client,
            "/login",
            username=name,
            password="DemoOnly123!"
        )

        self.assertEqual(
            response.status_code, 302
        )

        return client


    # Create authenticated socket connection
    def connect(self, client):

        socket = self.socketio.test_client(
            self.app,
            flask_test_client=client
        )

        self.assertTrue(
            socket.is_connected()
        )

        self.addCleanup(
            lambda: socket.disconnect()
            if socket.is_connected()
            else None
        )

        socket.get_received()

        return socket


    # TEST 1: Registration and password hashing
    def test_registration_and_hash(self):

        self.login("Alice")

        with database(self.path) as db:

            hashed = db.execute(
                "SELECT password_hash FROM users"
            ).fetchone()[0]

        self.assertNotEqual(
            hashed,
            "DemoOnly123!"
        )


    # TEST 2: Duplicate registration and invalid login
    def test_duplicate_and_invalid_login(self):

        self.login("Alice")

        client = self.app.test_client()

        client.get("/register")

        response = self.post(
            client,
            "/register",
            username="alice",
            password="DemoOnly123!"
        )

        self.assertIn(
            b"Username already exists",
            response.data
        )

        client.get("/login")

        response = self.post(
            client,
            "/login",
            username="Alice",
            password="Wrong123"
        )

        self.assertIn(
            b"Invalid username or password",
            response.data
        )


    # TEST 3: Reject unauthenticated socket
    def test_unauthenticated_socket(self):

        socket = self.socketio.test_client(
            self.app
        )

        self.assertFalse(
            socket.is_connected()
        )

        response = self.app.test_client().get(
            "/chat"
        )

        self.assertEqual(
            response.status_code, 302
        )


    # TEST 4: Two-way messaging and history
    def test_two_way_chat_and_history(self):

        alice = self.connect(
            self.login("Alice")
        )

        bob_http = self.login("Bob")

        bob = self.connect(bob_http)

        alice.get_received()

        result = alice.emit(
            "chat_message",
            {
                "body": "Hello Bob",
                "room": "General"
            },
            callback=True
        )

        self.assertTrue(result["ok"])

        received = [
            event["args"][0]
            for event in bob.get_received()
            if event["name"] == "chat_message"
        ]

        self.assertEqual(
            received[0]["username"],
            "Alice"
        )

        self.assertEqual(
            received[0]["body"],
            "Hello Bob"
        )

        result = bob.emit(
            "chat_message",
            {
                "body": "Hello Alice",
                "room": "General"
            },
            callback=True
        )

        self.assertTrue(result["ok"])

        self.assertTrue(
            any(
                event["args"][0]["body"] == "Hello Alice"
                for event in alice.get_received()
                if event["name"] == "chat_message"
            )
        )

        bob.disconnect()

        self.assertTrue(
            any(
                event["name"] == "presence"
                and "left" in event["args"][0]["message"]
                for event in alice.get_received()
            )
        )

        other = self.socketio.test_client(
            self.app,
            flask_test_client=bob_http
        )

        self.addCleanup(
            lambda: other.disconnect()
            if other.is_connected()
            else None
        )

        histories = [
            event["args"][0]["history"]
            for event in other.get_received()
            if event["name"] == "room_state"
        ]

        self.assertEqual(
            [message["body"] for message in histories[0]],
            ["Hello Bob", "Hello Alice"]
        )


    # TEST 5: Message validation
    def test_message_validation(self):

        alice = self.connect(
            self.login("Alice")
        )

        invalid_messages = [
            "",
            "   ",
            "x" * 1001,
            123
        ]

        for body in invalid_messages:

            result = alice.emit(
                "chat_message",
                {
                    "body": body,
                    "room": "General"
                },
                callback=True
            )

            self.assertFalse(result["ok"])

        with database(self.path) as db:

            count = db.execute(
                "SELECT COUNT(*) FROM messages"
            ).fetchone()[0]

        self.assertEqual(count, 0)


    # TEST 6: Logout and disconnection
    def test_logout_disconnects(self):

        client = self.login("Alice")

        socket = self.connect(client)

        client.get("/chat")

        response = self.post(
            client,
            "/logout"
        )

        self.assertEqual(
            response.status_code, 302
        )

        self.assertFalse(
            socket.is_connected()
        )


    # TEST 7: Room creation and isolation
    def test_rooms_and_isolation(self):

        alice = self.connect(
            self.login("Alice")
        )

        bob = self.connect(
            self.login("Bob")
        )

        result = alice.emit(
            "create_room",
            {"room": "Study Group"},
            callback=True
        )

        self.assertTrue(result["ok"])

        self.assertIn(
            "Study Group",
            list_rooms(self.path)
        )

        bob.get_received()

        result = alice.emit(
            "chat_message",
            {
                "body": "Study only",
                "room": "Study Group"
            },
            callback=True
        )

        self.assertTrue(result["ok"])

        # Bob should not receive messages in General
        self.assertFalse(
            any(
                event["name"] == "chat_message"
                for event in bob.get_received()
            )
        )

        # Prevent sending to a room not joined
        result = alice.emit(
            "chat_message",
            {
                "body": "Wrong room",
                "room": "General"
            },
            callback=True
        )

        self.assertFalse(result["ok"])

        # Bob joins the Study Group room
        result = bob.emit(
            "join_room",
            {"room": "study group"},
            callback=True
        )

        self.assertTrue(result["ok"])

        state = next(
            event["args"][0]
            for event in bob.get_received()
            if event["name"] == "room_state"
        )

        self.assertEqual(
            state["room"],
            "Study Group"
        )

        self.assertEqual(
            [message["body"] for message in state["history"]],
            ["Study only"]
        )

        result = bob.emit(
            "chat_message",
            {
                "body": "Reply",
                "room": "Study Group"
            },
            callback=True
        )

        self.assertTrue(result["ok"])

        self.assertTrue(
            any(
                event["name"] == "chat_message"
                and event["args"][0]["body"] == "Reply"
                for event in alice.get_received()
            )
        )


    # TEST 8: Room name validation
    def test_room_validation(self):

        alice = self.connect(
            self.login("Alice")
        )

        invalid_rooms = [
            "",
            "x",
            "<script>",
            "a" * 31,
            123,
            "general"
        ]

        for room in invalid_rooms:

            result = alice.emit(
                "create_room",
                {"room": room},
                callback=True
            )

            self.assertFalse(result["ok"])

        result = alice.emit(
            "join_room",
            {"room": "Missing"},
            callback=True
        )

        self.assertFalse(result["ok"])

        self.assertEqual(
            list_rooms(self.path),
            ["General"]
        )


    # TEST 9: Emoji conversion
    def test_emoji_conversion(self):

        alice = self.connect(
            self.login("Alice")
        )

        result = alice.emit(
            "chat_message",
            {
                "body": "Hello :smile: :heart: :unknown:",
                "room": "General"
            },
            callback=True
        )

        self.assertTrue(result["ok"])

        messages = get_messages(self.path)

        self.assertEqual(
            messages[0]["body"],
            "Hello 😄 ❤️ :unknown:"
        )


    # TEST 10: Database persistence
    def test_persistence_and_migration(self):

        alice = self.connect(
            self.login("Alice")
        )

        alice.emit(
            "chat_message",
            {
                "body": "Original history",
                "room": "General"
            },
            callback=True
        )

        alice.emit(
            "create_room",
            {"room": "Projects"},
            callback=True
        )

        alice.emit(
            "chat_message",
            {
                "body": "Project history",
                "room": "Projects"
            },
            callback=True
        )

        # Reinitialize database
        init_db(self.path)

        self.assertIn(
            "Projects",
            list_rooms(self.path)
        )

        self.assertEqual(
            get_messages(self.path)[0]["body"],
            "Original history"
        )

        self.assertEqual(
            get_messages(
                self.path, "Projects"
            )[0]["body"],
            "Project history"
        )

        # Verify login after server restart
        renewed, _ = create_app(self.path)

        http = renewed.test_client()

        http.get("/login")

        response = self.post(
            http,
            "/login",
            username="Alice",
            password="DemoOnly123!"
        )

        self.assertEqual(
            response.status_code, 302
        )


    # TEST 11: Compatibility with old database
    def test_upgrade_from_old_database(self):

        old_path = Path(
            self.temp.name
        ) / "old.db"

        db = sqlite3.connect(old_path)

        try:

            db.executescript("""
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL
                    COLLATE NOCASE UNIQUE,
                    password_hash TEXT NOT NULL
                );

                CREATE TABLE messages (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL,
                    room TEXT NOT NULL DEFAULT 'General',
                    body TEXT NOT NULL,
                    sent_at TEXT NOT NULL
                );

                INSERT INTO messages(
                    username, room, body, sent_at
                )
                VALUES (
                    'Alice',
                    'General',
                    'Day 9 message',
                    '2027-01-01T10:00:00+00:00'
                );
            """)

            db.commit()

        finally:
            db.close()

        init_db(old_path)

        self.assertEqual(
            list_rooms(old_path),
            ["General"]
        )

        self.assertEqual(
            get_messages(old_path)[0]["body"],
            "Day 9 message"
        )


# Run tests
if __name__ == "__main__":

    unittest.main()
