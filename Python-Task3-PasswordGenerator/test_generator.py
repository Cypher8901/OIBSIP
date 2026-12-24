
import string
import unittest

from generator import (
    generate_password,
    check_strength,
    AMBIGUOUS
)


class TestPasswordGenerator(unittest.TestCase):

    def test_password_length(self):
        for length in [8, 12, 16, 32, 64]:
            password = generate_password(length)
            self.assertEqual(len(password), length)

    def test_character_types(self):
        for _ in range(100):
            password = generate_password(16)

            self.assertTrue(any(c.isupper() for c in password))
            self.assertTrue(any(c.islower() for c in password))
            self.assertTrue(any(c.isdigit() for c in password))

            self.assertTrue(
                any(c in string.punctuation for c in password)
            )

    def test_selected_types(self):
        password = generate_password(
            16, True, False, True, False
        )

        allowed = string.ascii_uppercase + string.digits

        self.assertTrue(all(c in allowed for c in password))

    def test_invalid_length(self):
        for length in [0, -5, 7, 65]:
            with self.assertRaises(ValueError):
                generate_password(length)

    def test_invalid_character_selection(self):
        with self.assertRaises(ValueError):
            generate_password(
                16, True, False, False, False
            )

        with self.assertRaises(ValueError):
            generate_password(
                16, False, False, False, False
            )

    def test_ambiguous_characters(self):
        password = generate_password(
            64, exclude_ambiguous=True
        )

        self.assertFalse(
            any(c in AMBIGUOUS for c in password)
        )

    def test_strength(self):
        self.assertEqual(
            check_strength("abcd1234")[0], "Weak"
        )

        self.assertEqual(
            check_strength("abcd1234ABCD")[0], "Medium"
        )

        self.assertEqual(
            check_strength("abcd1234ABCD!@#$")[0], "Strong"
        )


if __name__ == "__main__":
    unittest.main()
