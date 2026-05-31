"""Tests for clinic registration, login, and protected route."""


def _register(client, email="clinic@example.com", password="secret123"):
    return client.post(
        "/auth/register",
        json={"name": "Smile Clinic", "email": email, "password": password},
    )


def test_register_success(client):
    r = _register(client)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "clinic@example.com"
    assert "id" in body
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_email(client):
    _register(client, email="dup@example.com")
    r = _register(client, email="dup@example.com")
    assert r.status_code == 409


def test_register_rejects_short_password(client):
    r = client.post(
        "/auth/register",
        json={"name": "X", "email": "x@example.com", "password": "short"},
    )
    assert r.status_code == 422


def test_login_success(client):
    _register(client, email="login@example.com", password="secret123")
    r = client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "secret123"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    _register(client, email="wrong@example.com", password="secret123")
    r = client.post(
        "/auth/login",
        json={"email": "wrong@example.com", "password": "WRONGpass"},
    )
    assert r.status_code == 401


def test_me_requires_token(client):
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_me_with_valid_token(client):
    _register(client, email="me@example.com", password="secret123")
    login = client.post(
        "/auth/login",
        json={"email": "me@example.com", "password": "secret123"},
    )
    token = login.json()["access_token"]
    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "me@example.com"
