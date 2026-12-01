from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, TypeAdapter, field_validator

MAX_URL_LENGTH = 2048

_http_url_adapter = TypeAdapter(AnyHttpUrl)


class CreateLinkRequest(BaseModel):
    original_url: str

    @field_validator("original_url", mode="before")
    @classmethod
    def check_length(cls, v):
        if isinstance(v, str) and len(v) > MAX_URL_LENGTH:
            raise ValueError(
                f"original_url must be at most {MAX_URL_LENGTH} characters"
            )
        return v

    @field_validator("original_url")
    @classmethod
    def check_http_url(cls, v: str) -> str:
        _http_url_adapter.validate_python(v)  # validate only
        return v  # keep the raw string as submitted (no normalization)


class LinkResponse(BaseModel):
    short_code: str
    original_url: str
    short_url: str
    created_at: datetime
    click_count: int


class ErrorResponse(BaseModel):
    detail: str
