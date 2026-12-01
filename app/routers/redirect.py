"""Redirect router: GET /{short_code} -> 307 to the original URL."""
import sqlite3

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, RedirectResponse, Response

from app import service
from app.db import get_conn
from app.schemas import ErrorResponse

router = APIRouter()


@router.get(
    "/{short_code}",
    status_code=307,
    response_class=RedirectResponse,
    responses={404: {"model": ErrorResponse}},
)
def redirect(short_code: str, conn: sqlite3.Connection = Depends(get_conn)):
    record = service.record_click(conn, short_code)
    if record is None:
        return JSONResponse(
            status_code=404, content=ErrorResponse(detail="short code not found").model_dump()
        )
    url = record.original_url
    try:
        url.encode("latin-1")
    except UnicodeEncodeError:
        # Header values must be latin-1; RedirectResponse percent-encodes the rest.
        return RedirectResponse(url=url, status_code=307)
    # Set Location verbatim: RedirectResponse would re-quote characters like < >.
    return Response(status_code=307, headers={"Location": url})
