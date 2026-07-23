def _create_subject(client, headers, name="Organic Chemistry"):
    resp = client.post("/api/v1/subjects", json={"name": name, "emoji": "🧪", "color": "teal"}, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_create_and_list_subjects(client, auth_headers):
    _create_subject(client, auth_headers)
    resp = client.get("/api/v1/subjects", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["name"] == "Organic Chemistry"


def test_get_subject_by_id(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    resp = client.get(f"/api/v1/subjects/{subject['id']}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == subject["id"]


def test_update_subject(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    resp = client.put(f"/api/v1/subjects/{subject['id']}", json={"name": "Inorganic Chemistry"}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Inorganic Chemistry"


def test_delete_subject(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    resp = client.delete(f"/api/v1/subjects/{subject['id']}", headers=auth_headers)
    assert resp.status_code == 204
    resp2 = client.get(f"/api/v1/subjects/{subject['id']}", headers=auth_headers)
    assert resp2.status_code == 404


def test_get_nonexistent_subject_404(client, auth_headers):
    import uuid

    resp = client.get(f"/api/v1/subjects/{uuid.uuid4()}", headers=auth_headers)
    assert resp.status_code == 404


def test_user_cannot_access_another_users_subject(client, auth_headers):
    subject = _create_subject(client, auth_headers)

    other_user = client.post(
        "/api/v1/auth/register",
        json={"name": "Other User", "email": "other@example.com", "password": "ValidPass1"},
    ).json()
    other_headers = {"Authorization": f"Bearer {other_user['access_token']}"}

    resp = client.get(f"/api/v1/subjects/{subject['id']}", headers=other_headers)
    assert resp.status_code == 403

    resp2 = client.delete(f"/api/v1/subjects/{subject['id']}", headers=other_headers)
    assert resp2.status_code == 403
