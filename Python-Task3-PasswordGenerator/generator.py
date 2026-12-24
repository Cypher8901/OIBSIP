
import secrets
import string


AMBIGUOUS = "0O1lI|"


def generate_password(
    length,
    uppercase=True,
    lowercase=True,
    numbers=True,
    symbols=True,
    exclude_ambiguous=False
):
    if not isinstance(length, int) or not 8 <= length <= 64:
        raise ValueError("Password length must be between 8 and 64.")

    character_sets = []

    if uppercase:
        character_sets.append(string.ascii_uppercase)

    if lowercase:
        character_sets.append(string.ascii_lowercase)

    if numbers:
        character_sets.append(string.digits)

    if symbols:
        character_sets.append(string.punctuation)

    if len(character_sets) < 2:
        raise ValueError("Select at least two character types.")

    if exclude_ambiguous:
        character_sets = [
            "".join(c for c in group if c not in AMBIGUOUS)
            for group in character_sets
        ]

    all_characters = "".join(character_sets)

    while True:
        password = "".join(
            secrets.choice(all_characters)
            for _ in range(length)
        )

        if all(
            any(c in group for c in password)
            for group in character_sets
        ):
            return password


def check_strength(password):
    diversity = sum([
        any(c.isupper() for c in password),
        any(c.islower() for c in password),
        any(c.isdigit() for c in password),
        any(c in string.punctuation for c in password)
    ])

    length = len(password)

    if length >= 16 and diversity >= 3:
        return "Strong", 100, "#16A34A"

    elif length >= 12 and diversity >= 2:
        return "Medium", 60, "#E67E22"

    else:
        return "Weak", 30, "#DC2626"


if __name__ == "__main__":
    password = generate_password(16)

    print("Generated Password:", password)
    print("Strength:", check_strength(password)[0])
