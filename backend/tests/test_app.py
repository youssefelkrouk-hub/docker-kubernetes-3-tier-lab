from unittest.mock import MagicMock, patch
import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_version(client):
    resp = client.get("/version")
    assert resp.status_code == 200
    assert resp.get_json() == {"version": "v2"}


def test_health_ok(client):
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    with patch("app.connexion", return_value=mock_conn):
        resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_health_unavailable(client):
    with patch("app.connexion", side_effect=Exception("DB down")):
        resp = client.get("/health")
    assert resp.status_code == 503
    assert resp.get_json() == {"status": "indisponible"}


def test_get_produits(client):
    mock_cur = MagicMock()
    mock_cur.fetchall.return_value = [(1, "Clavier"), (2, "Souris")]
    mock_cur.__enter__.return_value = mock_cur

    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cur
    mock_conn.__enter__.return_value = mock_conn

    with patch("app.connexion", return_value=mock_conn):
        resp = client.get("/api/produits")

    assert resp.status_code == 200
    assert resp.get_json() == [
        {"id": 1, "nom": "Clavier"},
        {"id": 2, "nom": "Souris"},
    ]


def test_post_produit_success(client):
    mock_cur = MagicMock()
    mock_cur.fetchone.return_value = (1,)
    mock_cur.__enter__.return_value = mock_cur

    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cur
    mock_conn.__enter__.return_value = mock_conn

    with patch("app.connexion", return_value=mock_conn):
        resp = client.post("/api/produits", json={"nom": "  Ecran  "})

    assert resp.status_code == 201
    assert resp.get_json() == {"id": 1, "nom": "Ecran"}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"nom": ""},
        {"nom": "   "},
        {"nom": "a" * 101},
    ],
)
def test_post_produit_invalid(client, payload):
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn

    with patch("app.connexion", return_value=mock_conn):
        resp = client.post("/api/produits", json=payload)

    assert resp.status_code == 400
    assert resp.get_json() == {"error": "Nom invalide"}
