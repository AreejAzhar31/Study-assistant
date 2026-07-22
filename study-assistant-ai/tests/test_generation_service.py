import json

import pytest

from app.services.generation_service import GenerationError, _parse_json_response


def test_parses_clean_json():
    raw = json.dumps({"a": 1, "b": "two"})
    assert _parse_json_response(raw) == {"a": 1, "b": "two"}


def test_strips_markdown_code_fence():
    raw = "```json\n" + json.dumps({"a": 1}) + "\n```"
    assert _parse_json_response(raw) == {"a": 1}


def test_strips_bare_code_fence_without_json_tag():
    raw = "```\n" + json.dumps({"a": 1}) + "\n```"
    assert _parse_json_response(raw) == {"a": 1}


def test_raises_generation_error_on_malformed_json():
    with pytest.raises(GenerationError):
        _parse_json_response("this is not json {{{")
