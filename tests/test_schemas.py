import pytest
from pydantic import ValidationError

from app.schemas import MAX_URL_LENGTH, CreateLinkRequest


def _url_of_length(n: int) -> str:
    prefix = "http://example.com/"
    return prefix + "a" * (n - len(prefix))


def test_missing_original_url_rejected():
    with pytest.raises(ValidationError):
        CreateLinkRequest()


def test_url_length_boundary():
    ok = _url_of_length(MAX_URL_LENGTH)
    assert len(ok) == 2048
    assert CreateLinkRequest(original_url=ok).original_url == ok
    with pytest.raises(ValidationError):
        CreateLinkRequest(original_url=_url_of_length(MAX_URL_LENGTH + 1))


@pytest.mark.parametrize(
    "bad", ["ftp://example.com/file", "http://", "https://", "example.com", ""]
)
def test_bad_scheme_or_hostless_rejected(bad):
    with pytest.raises(ValidationError):
        CreateLinkRequest(original_url=bad)


@pytest.mark.parametrize(
    "url", ["http://example.com", "HTTP://Example.com:80", "https://example.com/a b"]
)
def test_valid_url_returned_unchanged(url):
    assert CreateLinkRequest(original_url=url).original_url == url


def test_no_trailing_slash_added():
    assert CreateLinkRequest(original_url="http://example.com").original_url == "http://example.com"
