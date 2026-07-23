def _create_subject(client, headers):
    return client.post("/api/v1/subjects", json={"name": "Data Structures", "emoji": "🧩", "color": "ink"}, headers=headers).json()


def _create_topic(client, headers, subject_id, name="Binary Search Trees"):
    return client.post("/api/v1/topics", json={"name": name, "subject_id": subject_id}, headers=headers).json()


def test_create_study_pack_auto_creates_note(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    resp = client.post(
        "/api/v1/study-packs",
        json={"title": "BSTs", "subject_id": subject["id"], "topic_ids": []},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    pack = resp.json()
    assert pack["progress"] == 0
    assert pack["is_favorite"] is False

    note_resp = client.get(f"/api/v1/study-packs/{pack['id']}/notes", headers=auth_headers)
    assert note_resp.status_code == 200
    assert note_resp.json()["content"] == ""


def test_study_pack_with_topics_returns_topic_names(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    topic = _create_topic(client, auth_headers, subject["id"])
    resp = client.post(
        "/api/v1/study-packs",
        json={"title": "BSTs", "subject_id": subject["id"], "topic_ids": [topic["id"]]},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["topics"] == ["Binary Search Trees"]


def test_study_pack_rejects_topic_from_different_subject(client, auth_headers):
    subject1 = _create_subject(client, auth_headers)
    subject2 = client.post("/api/v1/subjects", json={"name": "Other Subject"}, headers=auth_headers).json()
    topic_from_subject2 = _create_topic(client, auth_headers, subject2["id"])

    resp = client.post(
        "/api/v1/study-packs",
        json={"title": "Mismatched", "subject_id": subject1["id"], "topic_ids": [topic_from_subject2["id"]]},
        headers=auth_headers,
    )
    assert resp.status_code == 400


def test_update_notes(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    pack = client.post("/api/v1/study-packs", json={"title": "BSTs", "subject_id": subject["id"]}, headers=auth_headers).json()

    resp = client.put(f"/api/v1/study-packs/{pack['id']}/notes", json={"content": "A BST keeps left < node < right."}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["content"] == "A BST keeps left < node < right."


def test_flashcard_crud_and_mark_learned(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    pack = client.post("/api/v1/study-packs", json={"title": "BSTs", "subject_id": subject["id"]}, headers=auth_headers).json()

    card = client.post(
        "/api/v1/flashcards",
        json={"study_pack_id": pack["id"], "front": "What is a BST?", "back": "A binary search tree."},
        headers=auth_headers,
    ).json()
    assert card["learned"] is False

    updated = client.put(f"/api/v1/flashcards/{card['id']}", json={"learned": True}, headers=auth_headers).json()
    assert updated["learned"] is True

    listed = client.get(f"/api/v1/study-packs/{pack['id']}/flashcards", headers=auth_headers).json()
    assert len(listed) == 1

    del_resp = client.delete(f"/api/v1/flashcards/{card['id']}", headers=auth_headers)
    assert del_resp.status_code == 204


def test_deleting_study_pack_cascades_flashcards(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    pack = client.post("/api/v1/study-packs", json={"title": "BSTs", "subject_id": subject["id"]}, headers=auth_headers).json()
    card = client.post(
        "/api/v1/flashcards",
        json={"study_pack_id": pack["id"], "front": "Q", "back": "A"},
        headers=auth_headers,
    ).json()

    del_resp = client.delete(f"/api/v1/study-packs/{pack['id']}", headers=auth_headers)
    assert del_resp.status_code == 204

    get_card_resp = client.put(f"/api/v1/flashcards/{card['id']}", json={"learned": True}, headers=auth_headers)
    assert get_card_resp.status_code == 404


def test_favorite_toggle(client, auth_headers):
    subject = _create_subject(client, auth_headers)
    pack = client.post("/api/v1/study-packs", json={"title": "BSTs", "subject_id": subject["id"]}, headers=auth_headers).json()

    resp1 = client.post(f"/api/v1/favorites/toggle/{pack['id']}", headers=auth_headers)
    assert resp1.status_code == 200
    assert resp1.json()["detail"] == "favorited"

    pack_after = client.get(f"/api/v1/study-packs/{pack['id']}", headers=auth_headers).json()
    assert pack_after["is_favorite"] is True

    resp2 = client.post(f"/api/v1/favorites/toggle/{pack['id']}", headers=auth_headers)
    assert resp2.json()["detail"] == "unfavorited"
