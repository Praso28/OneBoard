import pytest

from llm import ReplayLLM, parse_json


def test_plain_json():
    assert parse_json('{"a": 1}') == {"a": 1}


def test_markdown_fenced_json():
    assert parse_json('Here you go:\n```json\n{"a": 2}\n```') == {"a": 2}


def test_json_inside_prose():
    assert parse_json('Sure! {"action": "ask_questions"} hope that helps') == {"action": "ask_questions"}


def test_fallback_field_extraction_for_broken_json():
    broken = '{"file_path": "app.py", "code": "print("hi")\\nx = 1", "notes": "ok"}'
    out = parse_json(broken)
    assert out["file_path"] == "app.py"
    assert 'print("hi")' in out["code"]
    assert out["notes"] == "ok"


def test_garbage_raises():
    with pytest.raises(ValueError):
        parse_json("no json here")


def test_top_level_list_is_rejected():
    with pytest.raises(ValueError):
        parse_json("[1, 2, 3]")


def test_replay_serves_in_order_then_errors(tmp_path):
    rec = tmp_path / "run.jsonl"
    rec.write_text('{"response": "{\\"n\\": 1}"}\n{"response": "{\\"n\\": 2}"}\n')
    replay = ReplayLLM.from_file(rec)
    assert replay.query_json("s", "u") == {"n": 1}
    assert replay.query_json("s", "u") == {"n": 2}
    assert "error" in replay.query_json("s", "u")


def test_ollama_errors_become_error_dict(monkeypatch):
    from llm import OllamaLLM

    provider = OllamaLLM(host="http://127.0.0.1:9", record_path="")

    def boom(*a, **k):
        raise ConnectionError("refused")

    monkeypatch.setattr(provider, "_chat", boom)
    assert provider.query_json("s", "u")["status"] == "failed"
