"""JSON API routes for creating and reading links."""
import sqlite3
from typing import Callable

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, Response

from app.db import get_conn
from app.deps import get_code_generator
from app.schemas import CreateLinkRequest, ErrorResponse, LinkResponse
from app.service import CollisionExhaustedError, create_link, delete_link, get_link

router = APIRouter()


@router.post(
    "/api/links",
    status_code=201,
    response_model=LinkResponse,
    responses={500: {"model": ErrorResponse}},
)
def create_link_endpoint(
    body: CreateLinkRequest,
    request: Request,
    conn: sqlite3.Connection = Depends(get_conn),
    code_generator: Callable[[], str] = Depends(get_code_generator),
):
    base_url = str(request.base_url)
    try:
        record = create_link(
            conn, body.original_url, base_url, code_generator=code_generator
        )
    except CollisionExhaustedError as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return record


@router.get(
    "/api/links/{short_code}",
    response_model=LinkResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_link_endpoint(
    short_code: str,
    request: Request,
    conn: sqlite3.Connection = Depends(get_conn),
):
    record = get_link(conn, short_code)
    if record is None:
        return JSONResponse(status_code=404, content={"detail": "link not found"})
    short_url = f"{str(request.base_url).rstrip('/')}/{record.short_code}"
    return LinkResponse(
        short_code=record.short_code,
        original_url=record.original_url,
        short_url=short_url,
        created_at=record.created_at,
        click_count=record.click_count,
    )


@router.delete(
    "/api/links/{short_code}",
    status_code=204,
    response_class=Response,
    responses={404: {"model": ErrorResponse}},
)
def delete_link_endpoint(
    short_code: str,
    conn: sqlite3.Connection = Depends(get_conn),
) -> Response:
    """Delete a link; 204 on success, 404 if the short code is unknown."""
    if not delete_link(conn, short_code):
        return JSONResponse(status_code=404, content={"detail": "link not found"})
    return Response(status_code=204)
