import tempfile
import unittest
from pathlib import Path

from app import create_app
from database import database


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "test.db"
        self.app, self.socketio = create_app(self.path)
        self.app.config["TESTING"] = True
        self.addCleanup(self.temp.cleanup)

    def post(self, client, url, **fields):
        with client.session_transaction() as session:
            token = session["csrf_token"]
        return client.post(url, data={**fields, "csrf_token": token})

    def login(self, name):
        client = self.app.test_client()
        client.get("/register")
        self.assertEqual(self.post(client, "/register", username=name,
                                   password="DemoOnly123!").status_code, 302)
        client.get("/login")
        self.assertEqual(self.post(client, "/login", username=name,
                                   password="DemoOnly123!").status_code, 302)
        return client

    def connect(self, client):
        socket = self.socketio.test_client(self.app, flask_test_client=client)
        self.assertTrue(socket.is_connected())
        self.addCleanup(lambda: socket.disconnect() if socket.is_connected() else None)
        socket.get_received()
        return socket

    def test_registration_and_hash(self):
        self.login("Alice")
        with database(self.path) as db:
            hashed = db.execute("SELECT password_hash FROM users").fetchone()[0]
        self.assertNotEqual(hashed, "DemoOnly123!")

    def test_duplicate_and_invalid_login(self):
        self.login("Alice")
        client = self.app.test_client()
        client.get("/register")
        response = self.post(client, "/register", username="alice", password="DemoOnly123!")
        self.assertIn(b"Username already exists", response.data)
        client.get("/login")
        response = self.post(client, "/login", username="Alice", password="Wrong123")
        self.assertIn(b"Invalid username or password", response.data)

    def test_unauthenticated_socket(self):
        socket = self.socketio.test_client(self.app)
        self.assertFalse(socket.is_connected())
        self.assertEqual(self.app.test_client().get("/chat").status_code, 302)

    def test_two_way_chat_and_history(self):
        alice = self.connect(self.login("Alice"))
        bob_http = self.login("Bob")
        bob = self.connect(bob_http)
        alice.get_received()
        self.assertTrue(alice.emit("chat_message", {"body": "Hello Bob"}, callback=True)["ok"])
        received = [e["args"][0] for e in bob.get_received() if e["name"] == "chat_message"]
        self.assertEqual(received[0]["username"], "Alice")
        self.assertEqual(received[0]["body"], "Hello Bob")
        self.assertTrue(bob.emit("chat_message", {"body": "Hello Alice"}, callback=True)["ok"])
        self.assertTrue(any(e["args"][0]["body"] == "Hello Alice" for e in alice.get_received() if e["name"] == "chat_message"))
        bob.disconnect()
        self.assertTrue(any(e["name"] == "presence" and "left" in e["args"][0]["message"] for e in alice.get_received()))
        other = self.socketio.test_client(self.app, flask_test_client=bob_http)
        self.addCleanup(lambda: other.disconnect() if other.is_connected() else None)
        histories = [e["args"][0] for e in other.get_received() if e["name"] == "history"]
        self.assertEqual([m["body"] for m in histories[0]], ["Hello Bob", "Hello Alice"])

    def test_message_validation(self):
        alice = self.connect(self.login("Alice"))
        for body in ("", "   ", "x" * 1001, 123):
            self.assertFalse(alice.emit("chat_message", {"body": body}, callback=True)["ok"])
        with database(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM messages").fetchone()[0], 0)

    def test_logout_disconnects(self):
        client = self.login("Alice")
        socket = self.connect(client)
        client.get("/chat")
        self.assertEqual(self.post(client, "/logout").status_code, 302)
        self.assertFalse(socket.is_connected())


if __name__ == "__main__":
    unittest.main()
