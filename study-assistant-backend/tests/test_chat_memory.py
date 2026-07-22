def test_create_chat_session_defaults_to_empty_memory(client, auth_headers):
    resp = client.post("/api/v1/chat-sessions", json={"title": "New chat"}, headers=auth_headers)
    assert resp.status_code == 201
    assert resp.json()["memory"] == {}


def test_memory_merge_preserves_existing_keys(client, auth_headers):
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()

    r1 = client.patch(
        f"/api/v1/chat-sessions/{session['id']}/memory",
        json={"memory": {"skill_level": "beginner"}, "merge": True},
        headers=auth_headers,
    )
    assert r1.status_code == 200
    assert r1.json()["memory"] == {"skill_level": "beginner"}

    r2 = client.patch(
        f"/api/v1/chat-sessions/{session['id']}/memory",
        json={"memory": {"topics_covered": ["recursion"]}, "merge": True},
        headers=auth_headers,
    )
    assert r2.status_code == 200
    assert r2.json()["memory"] == {"skill_level": "beginner", "topics_covered": ["recursion"]}


def test_memory_merge_overwrites_same_key(client, auth_headers):
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()
    client.patch(f"/api/v1/chat-sessions/{session['id']}/memory", json={"memory": {"skill_level": "beginner"}}, headers=auth_headers)
    resp = client.patch(f"/api/v1/chat-sessions/{session['id']}/memory", json={"memory": {"skill_level": "advanced"}}, headers=auth_headers)
    assert resp.json()["memory"] == {"skill_level": "advanced"}


def test_memory_replace_mode_discards_old_keys(client, auth_headers):
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()
    client.patch(f"/api/v1/chat-sessions/{session['id']}/memory", json={"memory": {"a": 1, "b": 2}}, headers=auth_headers)
    resp = client.patch(f"/api/v1/chat-sessions/{session['id']}/memory", json={"memory": {"c": 3}, "merge": False}, headers=auth_headers)
    assert resp.json()["memory"] == {"c": 3}


def test_memory_persists_across_get_requests(client, auth_headers):
    """Simulates 'surviving a restart' — memory written in one request must
    be readable via a completely separate GET, since it's stored in the DB
    and not held in any process-local state."""
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()
    client.patch(f"/api/v1/chat-sessions/{session['id']}/memory", json={"memory": {"skill_level": "beginner"}}, headers=auth_headers)

    fetched = client.get(f"/api/v1/chat-sessions/{session['id']}", headers=auth_headers)
    assert fetched.status_code == 200
    assert fetched.json()["memory"] == {"skill_level": "beginner"}


def test_add_and_list_chat_messages(client, auth_headers):
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()
    client.post(f"/api/v1/chat-sessions/{session['id']}/messages", json={"role": "user", "content": "hi"}, headers=auth_headers)
    client.post(f"/api/v1/chat-sessions/{session['id']}/messages", json={"role": "assistant", "content": "hello"}, headers=auth_headers)

    fetched = client.get(f"/api/v1/chat-sessions/{session['id']}", headers=auth_headers).json()
    assert len(fetched["messages"]) == 2
    assert fetched["messages"][0]["role"] == "user"


def test_user_cannot_access_another_users_session_memory(client, auth_headers):
    session = client.post("/api/v1/chat-sessions", json={"title": "t"}, headers=auth_headers).json()

    other = client.post(
        "/api/v1/auth/register",
        json={"name": "Other User", "email": "other2@example.com", "password": "ValidPass1"},
    ).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}

    resp = client.patch(
        f"/api/v1/chat-sessions/{session['id']}/memory",
        json={"memory": {"hacked": True}},
        headers=other_headers,
    )
    assert resp.status_code == 404
