import os
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def connexion():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("POSTGRES_DB", "produits"),
        user=os.getenv("POSTGRES_USER", "tpuser"),
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3
    )


def initialiser():
    with connexion() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS produits (
                    id SERIAL PRIMARY KEY,
                    nom VARCHAR(100) NOT NULL
                )
            """)


@app.route("/health")
def health():
    try:
        with connexion() as conn:
            pass
        return jsonify(status="ok")
    except Exception:
        return jsonify(status="indisponible"), 503


@app.route("/api/produits", methods=["GET", "POST"])
def produits():
    initialiser()
    with connexion() as conn:
        with conn.cursor() as cur:
            if request.method == "POST":
                data = request.get_json(silent=True) or {}
                nom = str(data.get("nom", "")).strip()
                if not nom or len(nom) > 100:
                    return jsonify(error="Nom invalide"), 400
                cur.execute(
                    "INSERT INTO produits(nom) VALUES(%s) RETURNING id",
                    (nom,)
                )
                return jsonify(id=cur.fetchone()[0], nom=nom), 201
            cur.execute("SELECT id, nom FROM produits ORDER BY id")
            return jsonify([
                {"id": identifiant, "nom": nom}
                for identifiant, nom in cur.fetchall()
            ])

# Nouvelle route ajoutée pour tester le Rolling Update
@app.route("/version")
def version():
    return jsonify(version="v2")