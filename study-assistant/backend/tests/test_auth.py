def test_register_returns_tokens_and_user(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Amina Raza", "email": "amina@example.com", "password": "ValidPass1"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "amina@example.com"
    assert body["user"]["name"] == "Amina Raza"
    assert "access_token" in body and "refresh_token" in body
    assert "hashed_password" not in body["user"]  # never leak the hash


def test_register_rejects_short_password(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "X Y", "email": "short@example.com", "password": "short"},
    )
    assert resp.status_code == 422


def test_register_rejects_short_name(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "X", "email": "shortname@example.com", "password": "ValidPass1"},
    )
    assert resp.status_code == 422


def test_register_duplicate_email_conflicts(client, registered_user):
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Another Name", "email": "test@example.com", "password": "ValidPass1"},
    )
    assert resp.status_code == 409


def test_login_with_correct_credentials(client, registered_user):
    resp = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "ValidPass1"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_with_wrong_password_returns_401(client, registered_user):
    resp = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "WrongPass1"})
    assert resp.status_code == 401


def test_me_requires_valid_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_returns_current_user(client, auth_headers):
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "test@example.com"


def test_refresh_rotates_token_and_invalidates_old_one(client, registered_user):
    old_refresh = registered_user["refresh_token"]

    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert resp.status_code == 200
    new_tokens = resp.json()
    assert new_tokens["refresh_token"] != old_refresh

    # Reusing the old (now-rotated) refresh token must fail.
    reuse_resp = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert reuse_resp.status_code == 401

    # But the new refresh token must work.
    resp2 = client.post("/api/v1/auth/refresh", json={"refresh_token": new_tokens["refresh_token"]})
    assert resp2.status_code == 200


def test_logout_revokes_refresh_token(client, registered_user):
    refresh_token = registered_user["refresh_token"]
    resp = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
    assert resp.status_code == 200

    reuse_resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert reuse_resp.status_code == 401


def test_protected_route_rejects_garbage_token(client):
    resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401
