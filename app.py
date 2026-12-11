import os
import socket
from flask import Flask, jsonify, redirect, render_template_string, request, url_for, flash

import psycopg2
import psycopg2.extras

APP_VERSION = "v1"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only")


def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ.get("DB_NAME", "gestion_commerciale"),
        user=os.environ.get("DB_USER", "dbadmin"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
    )


def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS tickets (
                   id SERIAL PRIMARY KEY,
                   title TEXT NOT NULL,
                   description TEXT,
                   status TEXT NOT NULL DEFAULT 'ouvert',
                   host TEXT,
                   created_at TIMESTAMP NOT NULL DEFAULT NOW()
               )"""
        )


PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>HelpDesk</title>
<style>
body{font-family:Arial,sans-serif;margin:30px auto;max-width:820px;color:#000}
table{border-collapse:collapse;width:100%}th,td{border:1px solid #000;padding:6px;text-align:left}
input,textarea{width:100%;box-sizing:border-box;margin:4px 0 10px}
.info{border:1px solid #000;padding:8px;margin-bottom:16px}
</style></head><body>
<h1>HelpDesk - Gestion des tickets</h1>
<div class="info">Version de l'application : <b>{{ version }}</b> |
Serveur : <b>{{ host }}</b></div>
{% for m in get_flashed_messages() %}<p><i>{{ m }}</i></p>{% endfor %}
<h2>Nouveau ticket</h2>
<form method="post" action="{{ url_for('create') }}">
<input name="title" placeholder="Titre" required>
<textarea name="description" placeholder="Description" rows="3"></textarea>
<button type="submit">Créer le ticket</button></form>
<h2>Tickets</h2>
<table><tr><th>#</th><th>Titre</th><th>Statut</th><th>Créé sur</th><th></th></tr>
{% for t in tickets %}<tr><td>{{ t.id }}</td><td>{{ t.title }}</td><td>{{ t.status }}</td>
<td>{{ t.host }}</td><td>{% if t.status != 'fermé' %}
<form method="post" action="{{ url_for('close', ticket_id=t.id) }}" style="margin:0">
<button type="submit">Fermer</button></form>{% endif %}</td></tr>
{% else %}<tr><td colspan="5">Aucun ticket.</td></tr>{% endfor %}
</table></body></html>"""


@app.get("/")
def index():
    try:
        init_db()
        with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute("SELECT id, title, status, host FROM tickets ORDER BY id DESC LIMIT 50")
            tickets = cur.fetchall()
    except Exception:
        return "Base de données indisponible", 503
    return render_template_string(PAGE, tickets=tickets, version=APP_VERSION, host=socket.gethostname())


@app.post("/tickets")
def create():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Le titre est obligatoire.")
        return redirect(url_for("index"))
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tickets (title, description, host) VALUES (%s, %s, %s)",
            (title, request.form.get("description", ""), socket.gethostname()),
        )
    flash("Ticket créé.")
    return redirect(url_for("index"))


@app.post("/tickets/<int:ticket_id>/close")
def close(ticket_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("UPDATE tickets SET status = 'fermé' WHERE id = %s", (ticket_id,))
    flash("Ticket fermé.")
    return redirect(url_for("index"))


@app.get("/health")
def health():
    """Vivacité : ne dépend pas de la base (utilisé par l'ALB)."""
    return jsonify(status="ok", host=socket.gethostname(), version=APP_VERSION)


@app.get("/ready")
def ready():
    """Disponibilité : vérifie la connexion à la base."""
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify(status="ready", host=socket.gethostname()), 200
    except Exception:
        return jsonify(status="database unavailable", host=socket.gethostname()), 503
