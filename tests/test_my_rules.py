import json

from test_starter_rules import call


def test_personal_notice_findable():
    r = call("search_notices", {"query": "return the borrowed tripod", "max_results": 3})
    assert "IIT-2026-219" in r.content[0].text


def test_every_call_is_audited(tmp_path, monkeypatch):
    log = tmp_path / "audit.log"
    monkeypatch.setenv("AUDIT_LOG", str(log))
    call("search_notices", {"query": "midterm"})
    call("search_notices", {"query": "midterm", "max_results": 99})
    call("get_notice", {"id": 5})
    lines = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 3
    assert lines[0]["outcome"] == "ok" and lines[1]["outcome"].startswith("error")


def test_no_write_tools():
    assert call("notices", {"action": "delete", "text": "IIT-2026-117"}).is_error