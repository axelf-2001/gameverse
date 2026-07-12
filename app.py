import os
import re
import sqlite3
from datetime import datetime
from urllib.parse import parse_qs, urlparse

from flask import Flask, flash, redirect, render_template, request, url_for


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "gameverse.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "gameverse-local-secret")


SAMPLE_GAMES = [
    {
        "name": "The Legend of Zelda: Breath of the Wild",
        "platform": "Nintendo Switch",
        "genre": "Aventura",
        "developer": "Nintendo EPD",
        "release_year": 2017,
        "rating": 9.8,
        "description": "Una aventura de mundo abierto que reinventa Hyrule con exploracion libre, acertijos ambientales y combates memorables.",
        "image_url": "https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=zw47_q9wbBE",
    },
    {
        "name": "Elden Ring",
        "platform": "PC",
        "genre": "RPG",
        "developer": "FromSoftware",
        "release_year": 2022,
        "rating": 9.7,
        "description": "Un RPG de accion desafiante con un enorme mundo fantastico, jefes imponentes y libertad para construir tu propio camino.",
        "image_url": "https://images.unsplash.com/photo-1612287230202-1ff1d85d1bdf?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=E3Huy2cdih0",
    },
    {
        "name": "God of War Ragnarok",
        "platform": "PlayStation 5",
        "genre": "Accion",
        "developer": "Santa Monica Studio",
        "release_year": 2022,
        "rating": 9.6,
        "description": "Kratos y Atreus viajan por los nueve reinos en una historia intensa con combate cinematografico y direccion artistica impecable.",
        "image_url": "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=EE-4GvjKcfs",
    },
    {
        "name": "Forza Horizon 5",
        "platform": "Xbox Series X|S",
        "genre": "Carreras",
        "developer": "Playground Games",
        "release_year": 2021,
        "rating": 9.3,
        "description": "Un festival automovilistico vibrante en Mexico con eventos variados, autos detallados y una conduccion accesible y espectacular.",
        "image_url": "https://images.unsplash.com/photo-1542362567-b07e54358753?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=FYH9n37B7Yw",
    },
    {
        "name": "Hades",
        "platform": "PC",
        "genre": "Roguelike",
        "developer": "Supergiant Games",
        "release_year": 2020,
        "rating": 9.5,
        "description": "Un roguelike agil y elegante donde cada intento revela nuevos dialogos, mejoras y capas de una historia mitologica.",
        "image_url": "https://images.unsplash.com/photo-1614294149010-950b698f72c0?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=91t0ha9x0AE",
    },
    {
        "name": "Stardew Valley",
        "platform": "PC",
        "genre": "Simulacion",
        "developer": "ConcernedApe",
        "release_year": 2016,
        "rating": 9.4,
        "description": "Una experiencia relajante de granja, comunidad y exploracion que combina gestion, relaciones y descubrimiento constante.",
        "image_url": "https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?auto=format&fit=crop&w=1400&q=80",
        "video_url": "https://www.youtube.com/watch?v=ot7uXNQskhs",
    },
]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the SQLite database and seed example games when it is empty."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                platform TEXT NOT NULL,
                genre TEXT NOT NULL,
                developer TEXT NOT NULL,
                release_year INTEGER NOT NULL,
                rating REAL NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT NOT NULL,
                video_url TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        total = conn.execute("SELECT COUNT(*) FROM games").fetchone()[0]
        if total == 0:
            for game in SAMPLE_GAMES:
                conn.execute(
                    """
                    INSERT INTO games
                    (name, platform, genre, developer, release_year, rating, description, image_url, video_url, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        game["name"],
                        game["platform"],
                        game["genre"],
                        game["developer"],
                        game["release_year"],
                        game["rating"],
                        game["description"],
                        game["image_url"],
                        game["video_url"],
                        datetime.utcnow().isoformat(timespec="seconds"),
                    ),
                )


def youtube_embed_url(url):
    """Normalize common YouTube URL formats into an embeddable URL."""
    if not url:
        return ""

    parsed = urlparse(url)
    host = parsed.netloc.lower().replace("www.", "")
    video_id = ""

    if host == "youtu.be":
        video_id = parsed.path.strip("/")
    elif "youtube.com" in host:
        if parsed.path.startswith("/watch"):
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        elif parsed.path.startswith("/embed/"):
            video_id = parsed.path.split("/embed/")[-1].split("/")[0]
        elif parsed.path.startswith("/shorts/"):
            video_id = parsed.path.split("/shorts/")[-1].split("/")[0]

    if re.fullmatch(r"[\w-]{6,}", video_id or ""):
        return f"https://www.youtube.com/embed/{video_id}"
    return url


def get_choices():
    with get_connection() as conn:
        platforms = [
            row["platform"]
            for row in conn.execute("SELECT DISTINCT platform FROM games ORDER BY platform")
        ]
        genres = [
            row["genre"]
            for row in conn.execute("SELECT DISTINCT genre FROM games ORDER BY genre")
        ]
    return platforms, genres


def validate_game(form):
    errors = []
    data = {
        "name": form.get("name", "").strip(),
        "platform": form.get("platform", "").strip(),
        "genre": form.get("genre", "").strip(),
        "developer": form.get("developer", "").strip(),
        "release_year": form.get("release_year", "").strip(),
        "rating": form.get("rating", "").strip(),
        "description": form.get("description", "").strip(),
        "image_url": form.get("image_url", "").strip(),
        "video_url": form.get("video_url", "").strip(),
    }

    required_labels = {
        "name": "Nombre",
        "platform": "Plataforma",
        "genre": "Genero",
        "developer": "Desarrollador",
        "release_year": "Anio de lanzamiento",
        "rating": "Calificacion",
        "description": "Descripcion",
        "image_url": "Imagen",
        "video_url": "Video",
    }
    for key, label in required_labels.items():
        if not data[key]:
            errors.append(f"{label} es obligatorio.")

    try:
        data["release_year"] = int(data["release_year"])
        if data["release_year"] < 1950 or data["release_year"] > datetime.now().year + 2:
            errors.append("El anio de lanzamiento no parece valido.")
    except ValueError:
        errors.append("El anio de lanzamiento debe ser un numero.")

    try:
        data["rating"] = float(data["rating"])
        if data["rating"] < 0 or data["rating"] > 10:
            errors.append("La calificacion debe estar entre 0 y 10.")
    except ValueError:
        errors.append("La calificacion debe ser un numero.")

    for url_key, label in [("image_url", "imagen"), ("video_url", "video")]:
        if data[url_key] and not data[url_key].startswith(("http://", "https://")):
            errors.append(f"La URL de {label} debe iniciar con http:// o https://.")

    return data, errors


@app.context_processor
def inject_helpers():
    return {"youtube_embed_url": youtube_embed_url}


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    platform = request.args.get("platform", "").strip()
    genre = request.args.get("genre", "").strip()

    query = "SELECT * FROM games WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR developer LIKE ? OR description LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if platform:
        query += " AND platform = ?"
        params.append(platform)
    if genre:
        query += " AND genre = ?"
        params.append(genre)
    query += " ORDER BY created_at DESC, id DESC"

    with get_connection() as conn:
        games = conn.execute(query, params).fetchall()
        latest = conn.execute(
            "SELECT * FROM games ORDER BY created_at DESC, id DESC LIMIT 3"
        ).fetchall()

    platforms, genres = get_choices()
    return render_template(
        "index.html",
        games=games,
        latest=latest,
        platforms=platforms,
        genres=genres,
        search=search,
        selected_platform=platform,
        selected_genre=genre,
    )


@app.route("/games/<int:game_id>")
def detail(game_id):
    with get_connection() as conn:
        game = conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()
    if game is None:
        flash("El videojuego solicitado no existe.", "error")
        return redirect(url_for("index"))
    return render_template("detail.html", game=game)


@app.route("/games/new", methods=["GET", "POST"])
def create_game():
    if request.method == "POST":
        data, errors = validate_game(request.form)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("form.html", game=data, mode="create")

        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO games
                (name, platform, genre, developer, release_year, rating, description, image_url, video_url, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["name"],
                    data["platform"],
                    data["genre"],
                    data["developer"],
                    data["release_year"],
                    data["rating"],
                    data["description"],
                    data["image_url"],
                    data["video_url"],
                    datetime.utcnow().isoformat(timespec="seconds"),
                ),
            )
        flash("Videojuego agregado correctamente.", "success")
        return redirect(url_for("detail", game_id=cursor.lastrowid))

    return render_template("form.html", game={}, mode="create")


@app.route("/games/<int:game_id>/edit", methods=["GET", "POST"])
def edit_game(game_id):
    with get_connection() as conn:
        game = conn.execute("SELECT * FROM games WHERE id = ?", (game_id,)).fetchone()
    if game is None:
        flash("El videojuego solicitado no existe.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        data, errors = validate_game(request.form)
        if errors:
            for error in errors:
                flash(error, "error")
            data["id"] = game_id
            return render_template("form.html", game=data, mode="edit")

        with get_connection() as conn:
            conn.execute(
                """
                UPDATE games
                SET name = ?, platform = ?, genre = ?, developer = ?, release_year = ?,
                    rating = ?, description = ?, image_url = ?, video_url = ?
                WHERE id = ?
                """,
                (
                    data["name"],
                    data["platform"],
                    data["genre"],
                    data["developer"],
                    data["release_year"],
                    data["rating"],
                    data["description"],
                    data["image_url"],
                    data["video_url"],
                    game_id,
                ),
            )
        flash("Videojuego actualizado correctamente.", "success")
        return redirect(url_for("detail", game_id=game_id))

    return render_template("form.html", game=game, mode="edit")


@app.route("/games/<int:game_id>/delete", methods=["POST"])
def delete_game(game_id):
    with get_connection() as conn:
        game = conn.execute("SELECT name FROM games WHERE id = ?", (game_id,)).fetchone()
        if game is None:
            flash("El videojuego solicitado no existe.", "error")
            return redirect(url_for("index"))
        conn.execute("DELETE FROM games WHERE id = ?", (game_id,))
    flash(f"{game['name']} fue eliminado.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
else:
    init_db()
