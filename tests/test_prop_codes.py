import random
import re
import sqlite3
from functools import partial

from hypothesis import given, settings, strategies as st

from app.codes import generate_code
from app.db import init_db
from app.service import create_link, list_links

CODE_RE = re.compile(r"[A-Za-z0-9]{6}")


# Feature: url-shortener, Property 4: Short codes are well-formed and unique
@settings(max_examples=100, deadline=None)
@given(
    seed=st.integers(min_value=0, max_value=2**32 - 1),
    paths=st.lists(st.text(alphabet="abcdefghij0123456789", max_size=20), min_size=1, max_size=40),
)
def test_short_codes_well_formed_and_unique(seed, paths):
    """**Validates: Requirements 3.1, 3.4**"""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    try:
        init_db(conn)
        generator = partial(generate_code, random.Random(seed))
        created = [
            create_link(conn, f"http://example.com/{p}", "http://testserver", code_generator=generator)
            for p in paths
        ]

        codes = [r.short_code for r in created]
        assert all(CODE_RE.fullmatch(c) for c in codes)
        assert len(set(codes)) == len(codes)

        stored = [r.short_code for r in list_links(conn)]
        assert len(stored) == len(paths)
        assert len(set(stored)) == len(stored)
        assert set(stored) == set(codes)
    finally:
        conn.close()
