import random
import string

_ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


def generate_code(rng: random.Random = random.Random()) -> str:
    """Return a random 6-character code from letters and digits."""
    return "".join(rng.choice(_ALPHABET) for _ in range(CODE_LENGTH))
