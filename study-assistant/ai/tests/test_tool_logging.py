import pytest

from app.core.tool_logging import get_recent_tool_calls, log_tool_call


def test_logs_successful_call():
    @log_tool_call("t_success")
    def add(a, b):
        return a + b

    result = add(2, 3)
    assert result == 5

    entry = get_recent_tool_calls(1)[0]
    assert entry["tool"] == "t_success"
    assert entry["status"] == "success"
    assert entry["duration_ms"] >= 0
    assert "started_at" in entry and "finished_at" in entry


def test_logs_failed_call_and_reraises():
    @log_tool_call("t_fail")
    def boom():
        raise ValueError("kaboom")

    with pytest.raises(ValueError):
        boom()

    entry = get_recent_tool_calls(1)[0]
    assert entry["tool"] == "t_fail"
    assert entry["status"] == "error"
    assert "kaboom" in entry["error"]


def test_redacts_sensitive_kwargs():
    @log_tool_call("t_secret")
    def call(access_token=None, password=None, safe=None):
        return "ok"

    call(access_token="secret-jwt", password="hunter2", safe="visible")
    entry = get_recent_tool_calls(1)[0]
    dumped = str(entry["args"])
    assert "secret-jwt" not in dumped
    assert "hunter2" not in dumped
    assert "visible" in dumped
