"""HTML stats page listing all links."""
import sqlite3
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader

from app import service
from app.db import get_conn

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

# Autoescaping is enabled explicitly so stored URLs render as text.
_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)

router = APIRouter()


@router.get("/stats", response_class=HTMLResponse)
def stats(request: Request, conn: sqlite3.Connection = Depends(get_conn)) -> HTMLResponse:
    links = service.list_links(conn)
    html = _env.get_template("stats.html").render(links=links)
    return HTMLResponse(html)
