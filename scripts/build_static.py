from __future__ import annotations

import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import app  # noqa: E402


DIST = ROOT / "dist"

ROUTES = {
    "/zh/": "zh/index.html",
    "/en/": "en/index.html",
    "/zh/collections/doors/": "zh/collections/doors/index.html",
    "/en/collections/doors/": "en/collections/doors/index.html",
    "/zh/collections/hardware/": "zh/collections/hardware/index.html",
    "/en/collections/hardware/": "en/collections/hardware/index.html",
    "/zh/veneers/": "zh/veneers/index.html",
    "/en/veneers/": "en/veneers/index.html",
    "/zh/craft/": "zh/craft/index.html",
    "/en/craft/": "en/craft/index.html",
    "/zh/contact/": "zh/contact/index.html",
    "/en/contact/": "en/contact/index.html",
}

ATTR_PATTERN = re.compile(r'(?P<prefix>\b(?:href|src|action)=)(?P<quote>["\'])(?P<url>[^"\']+)(?P=quote)')


def target_for_url(path: str) -> Path:
    clean_path = path.lstrip("/")
    if not clean_path or path.endswith("/"):
        return DIST / clean_path / "index.html"
    return DIST / clean_path


def relative_url(value: str, output_file: Path) -> str:
    parts = urlsplit(value)
    if parts.scheme or parts.netloc or not parts.path.startswith("/") or parts.path.startswith("//"):
        return value
    target = target_for_url(parts.path)
    relative = posixpath.relpath(
        target.as_posix(),
        start=output_file.parent.as_posix(),
    )
    return urlunsplit(("", "", relative, parts.query, parts.fragment))


def rewrite_html(html: str, output_file: Path) -> str:
    html = html.replace("<body ", '<body data-static="true" ', 1)

    def replace(match: re.Match[str]) -> str:
        value = relative_url(match.group("url"), output_file)
        return f'{match.group("prefix")}{match.group("quote")}{value}{match.group("quote")}'

    return ATTR_PATTERN.sub(replace, html)


def build() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    shutil.copytree(ROOT / "static", DIST / "static")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "index.html").write_text(
        """<!doctype html>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=zh/">
<link rel="canonical" href="zh/">
<title>HUAFA WOOD · 华发木业</title>
<a href="zh/">华发木业</a>
""",
        encoding="utf-8",
    )

    app.config.update(TESTING=True, STATIC_MODE=True)
    client = app.test_client()
    for route, output_name in ROUTES.items():
        response = client.get(route)
        if response.status_code != 200:
            raise RuntimeError(f"{route} returned HTTP {response.status_code}")
        output_file = DIST / output_name
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(
            rewrite_html(response.get_data(as_text=True), output_file),
            encoding="utf-8",
        )
        print(f"Built {route} -> {output_name}")


if __name__ == "__main__":
    build()
