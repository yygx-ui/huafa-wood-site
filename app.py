from __future__ import annotations

import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from content import CAPABILITIES, CONTACT, LOOKBOOK, PRODUCTS, TEXT


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "veneers.json"

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-change-this-secret-before-deploy"),
    DATABASE=Path(
        os.environ.get("DATABASE_PATH", ROOT / "instance" / "inquiries.sqlite3")
    ),
    MAX_CONTENT_LENGTH=1_000_000,
)


def load_veneers() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


VENEERS = load_veneers()


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    database = Path(app.config["DATABASE"])
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                language TEXT NOT NULL,
                name TEXT NOT NULL,
                company TEXT NOT NULL,
                contact TEXT NOT NULL,
                product TEXT NOT NULL,
                message TEXT NOT NULL,
                reference TEXT NOT NULL UNIQUE
            )
            """
        )
        connection.commit()


def csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(24)
        session["_csrf_token"] = token
    return token


def localized_product(product: dict, language: str) -> dict:
    item = dict(product)
    item["name_text"] = product["name"][language]
    item["description_text"] = product["description"][language]
    item["tags_text"] = product["tags"][language]
    return item


def localized_veneer(item: dict, language: str) -> dict:
    result = dict(item)
    if language == "zh":
        result["name"] = item["name_zh"]
        result["category_label"] = item["category_zh"]
    else:
        result["name"] = item["name_en"]
        result["category_label"] = item["category_en"]
    return result


@app.context_processor
def inject_site_context() -> dict:
    language = "zh"
    if request.view_args and request.view_args.get("lang") in TEXT:
        language = request.view_args["lang"]
    elif request.path.startswith("/en"):
        language = "en"
    alternate_language = "en" if language == "zh" else "zh"
    alternate_url = request.path
    if alternate_url.startswith(f"/{language}"):
        alternate_url = f"/{alternate_language}{alternate_url[len(language) + 1:]}"
    collections = [
        {
            "id": key,
            **TEXT[language]["collections"][key],
            "href": url_for("collection", lang=language, category=key),
        }
        for key in ("doors", "veneers", "hardware")
    ]
    return {
        "lang": language,
        "t": TEXT[language],
        "contact": CONTACT,
        "address": CONTACT["address_cn" if language == "zh" else "address_en"],
        "collections": collections,
        "alternate_language": alternate_language,
        "alternate_url": alternate_url,
        "csrf_token": csrf_token,
        "current_year": datetime.now().year,
        "static_mode": app.config.get("STATIC_MODE", False),
    }


@app.get("/")
def root():
    return redirect(url_for("home", lang="zh"))


@app.get("/<lang>/")
def home(lang: str):
    if lang not in TEXT:
        abort(404)
    door_products = [localized_product(item, lang) for item in PRODUCTS["doors"]]
    finish_products = [localized_veneer(item, lang) for item in VENEERS[:8]]
    return render_template(
        "home.html",
        page="home",
        door_products=door_products,
        finish_products=finish_products,
        capabilities=CAPABILITIES[lang],
        process=TEXT[lang]["craft"]["process"],
    )


@app.get("/<lang>/collections/<category>/")
def collection(lang: str, category: str):
    if lang not in TEXT or category not in TEXT[lang]["collections"]:
        abort(404)
    if category == "veneers":
        return redirect(url_for("veneers", lang=lang))
    data = TEXT[lang]["collections"][category]
    products = [localized_product(item, lang) for item in PRODUCTS.get(category, [])]
    return render_template(
        "collection.html",
        page=category,
        category=category,
        collection=data,
        products=products,
        lookbook=LOOKBOOK,
    )


@app.get("/<lang>/veneers/")
def veneers(lang: str):
    if lang not in TEXT:
        abort(404)
    localized = [localized_veneer(item, lang) for item in VENEERS]
    categories = []
    seen = set()
    for item in localized:
        if item["category"] in seen:
            continue
        seen.add(item["category"])
        categories.append(
            {
                "id": item["category"],
                "label": item["category_label"],
            }
        )
    return render_template(
        "veneers.html",
        page="veneers",
        veneers=localized,
        categories=categories,
    )


@app.get("/<lang>/craft/")
def craft(lang: str):
    if lang not in TEXT:
        abort(404)
    return render_template(
        "craft.html",
        page="craft",
        capabilities=CAPABILITIES[lang],
        process=TEXT[lang]["craft"]["process"],
    )


@app.route("/<lang>/contact/", methods=["GET", "POST"])
def contact_page(lang: str):
    if lang not in TEXT:
        abort(404)
    if request.method == "POST":
        posted_token = request.form.get("csrf_token", "")
        if not secrets.compare_digest(posted_token, session.get("_csrf_token", "")):
            flash(TEXT[lang]["contact"]["security_error"], "error")
            return redirect(url_for("contact_page", lang=lang, _anchor="inquiry"))

        name = request.form.get("name", "").strip()
        company = request.form.get("company", "").strip()
        contact_info = request.form.get("contact_info", "").strip()
        product = request.form.get("product", "").strip()
        message = request.form.get("message", "").strip()
        if not name or not contact_info or not message:
            flash(TEXT[lang]["contact"]["error"], "error")
            return redirect(url_for("contact_page", lang=lang, _anchor="inquiry"))

        reference = datetime.now(timezone.utc).strftime("HF%y%m%d") + secrets.token_hex(2).upper()
        db = get_db()
        db.execute(
            """
            INSERT INTO inquiries
                (created_at, language, name, company, contact, product, message, reference)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                lang,
                name[:100],
                company[:160],
                contact_info[:160],
                product[:180],
                message[:4000],
                reference,
            ),
        )
        db.commit()
        flash(f"{TEXT[lang]['contact']['success']}  {reference}", "success")
        return redirect(url_for("contact_page", lang=lang, _anchor="inquiry"))

    preselected = request.args.get("product", "").strip()
    return render_template(
        "contact.html",
        page="contact",
        preselected=preselected,
    )


@app.get("/healthz")
def healthz():
    return {"status": "ok", "veneers": len(VENEERS)}


@app.errorhandler(404)
def not_found(_error):
    language = "en" if request.path.startswith("/en") else "zh"
    return (
        render_template("404.html", page="404"),
        404,
    )


init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
