import logging
from uuid import UUID

import httpx

from app.core.config import settings
from app.core.tool_logging import log_tool_call

logger = logging.getLogger("ai.backend_client")


class BackendError(RuntimeError):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Backend error {status_code}: {detail}")


class BackendClient:
    """
    Thin wrapper around the Module 2 REST API.

    The AI service never authenticates on its own behalf — every call here
    forwards the bearer token the end user already sent to *this* service,
    so the backend's normal ownership checks apply unchanged.
    """

    def __init__(self, access_token: str):
        self._headers = {"Authorization": f"Bearer {access_token}"}

    def _client(self) -> httpx.Client:
        return httpx.Client(base_url=settings.BACKEND_BASE_URL, headers=self._headers, timeout=settings.BACKEND_REQUEST_TIMEOUT)

    def _handle(self, response: httpx.Response) -> dict | list | None:
        if response.status_code >= 400:
            detail = response.text
            try:
                detail = response.json().get("detail", detail)
            except Exception:  # noqa: BLE001
                pass
            raise BackendError(response.status_code, str(detail))
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    # -- Study packs -------------------------------------------------
    def get_study_pack(self, pack_id: UUID) -> dict:
        with self._client() as c:
            return self._handle(c.get(f"/study-packs/{pack_id}"))

    # -- Notes ---------------------------------------------------------
    def get_note(self, pack_id: UUID) -> dict:
        with self._client() as c:
            return self._handle(c.get(f"/study-packs/{pack_id}/notes"))

    @log_tool_call("backend_write_note")
    def update_note(self, pack_id: UUID, content: str) -> dict:
        with self._client() as c:
            return self._handle(c.put(f"/study-packs/{pack_id}/notes", json={"content": content}))

    # -- Flashcards ------------------------------------------------------
    def list_flashcards(self, pack_id: UUID) -> list:
        with self._client() as c:
            return self._handle(c.get(f"/study-packs/{pack_id}/flashcards")) or []

    @log_tool_call("backend_create_flashcard")
    def create_flashcard(self, pack_id: UUID, front: str, back: str) -> dict:
        with self._client() as c:
            return self._handle(
                c.post("/flashcards", json={"study_pack_id": str(pack_id), "front": front, "back": back})
            )

    @log_tool_call("backend_delete_flashcard")
    def delete_flashcard(self, flashcard_id: UUID) -> None:
        with self._client() as c:
            self._handle(c.delete(f"/flashcards/{flashcard_id}"))

    # -- Cheat sheets ------------------------------------------------
    def list_cheat_sheets(self, pack_id: UUID) -> list:
        with self._client() as c:
            return self._handle(c.get(f"/study-packs/{pack_id}/cheat-sheets")) or []

    @log_tool_call("backend_create_cheatsheet_section")
    def create_cheat_sheet_section(self, pack_id: UUID, heading: str, kind: str, content: dict) -> dict:
        with self._client() as c:
            return self._handle(
                c.post(
                    "/cheat-sheets",
                    json={"study_pack_id": str(pack_id), "heading": heading, "kind": kind, "content": content},
                )
            )

    @log_tool_call("backend_delete_cheatsheet_section")
    def delete_cheat_sheet_section(self, section_id: UUID) -> None:
        with self._client() as c:
            self._handle(c.delete(f"/cheat-sheets/{section_id}"))

    # -- Chat --------------------------------------------------------
    def get_chat_session(self, session_id: UUID) -> dict:
        with self._client() as c:
            return self._handle(c.get(f"/chat-sessions/{session_id}"))

    @log_tool_call("backend_create_chat_session")
    def create_chat_session(self, title: str, study_pack_id: UUID | None) -> dict:
        payload = {"title": title}
        if study_pack_id:
            payload["study_pack_id"] = str(study_pack_id)
        with self._client() as c:
            return self._handle(c.post("/chat-sessions", json=payload))

    @log_tool_call("backend_add_chat_message")
    def add_chat_message(self, session_id: UUID, role: str, content: str) -> dict:
        with self._client() as c:
            return self._handle(c.post(f"/chat-sessions/{session_id}/messages", json={"role": role, "content": content}))

    @log_tool_call("backend_update_session_memory")
    def update_session_memory(self, session_id: UUID, memory: dict, merge: bool = True) -> dict:
        """Persists durable facts the agent has learned so they survive an AI service restart."""
        with self._client() as c:
            return self._handle(c.patch(f"/chat-sessions/{session_id}/memory", json={"memory": memory, "merge": merge}))
