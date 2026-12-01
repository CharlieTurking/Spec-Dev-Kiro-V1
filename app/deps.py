"""FastAPI dependencies."""
from typing import Callable

from app.codes import generate_code


def get_code_generator() -> Callable[[], str]:
    """Default short code generator; tests override this to force collisions."""
    return generate_code
