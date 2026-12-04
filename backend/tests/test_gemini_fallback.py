"""Gemini REST fallback + scoring/parser edge cases.

These cover the real failure the user hit on Windows: Gemini returns
404 NOT_FOUND for a retired model (gemini-2.5-flash for new keys), and
the SDK call must fall back to plain REST before giving up.
"""
import httpx
import pytest
from google.genai import errors as genai_errors

from app.services import gemini, scoring
from app.services.diff import compute_changes
from app.services.parser import split_sections, validate_file_bytes


class _FakeResp:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    def json(self):
        return self._payload


def _rest_payload(text='{"summary": "x"}'):
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


def test_rest_fallback_success_on_sdk_404(monkeypatch):
    def fake_client():
        class C:
            class models:
                @staticmethod
                def generate_content(*a, **k):
                    raise genai_errors.APIError(404, {"error": {"message": "model retired"}})
        return C()
    monkeypatch.setattr(gemini, "_client", fake_client)
    monkeypatch.setattr(httpx, "post", lambda *a, **k: _FakeResp(200, _rest_payload('{"summary": "hi"}')))
    assert gemini._call_gemini("prompt") == '{"summary": "hi"}'


def test_rest_fallback_failure_reports_model(monkeypatch):
    def fake_client():
        class C:
            class models:
                @staticmethod
                def generate_content(*a, **k):
                    raise genai_errors.APIError(404, {"error": {"message": "model retired"}})
        return C()
    monkeypatch.setattr(gemini, "_client", fake_client)
    monkeypatch.setattr(httpx, "post", lambda *a, **k: _FakeResp(404, {}, "not found"))
    with pytest.raises(gemini.LLMError, match="404"):
        gemini._call_gemini("prompt")


def test_check_configured_model_found(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: _FakeResp(200, {"models": [{"name": "models/gemini-3.5-flash-lite"}]}))
    assert gemini.check_configured_model() is True


def test_check_configured_model_missing(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: _FakeResp(200, {"models": [{"name": "models/gemini-3.5-flash-lite"}]}))
    monkeypatch.setattr(gemini.get_settings(), "gemini_model", "gemini-2.5-flash")
    assert gemini.check_configured_model() is False


def test_503_retries_once_then_succeeds(monkeypatch):
    import time

    monkeypatch.setattr(time, "sleep", lambda s: None)
    calls = {"n": 0}

    class _Resp:
        text = '{"summary": "hi"}'

    def fake_client():
        class C:
            class models:
                @staticmethod
                def generate_content(*a, **k):
                    calls["n"] += 1
                    if calls["n"] == 1:
                        raise genai_errors.APIError(503, {"error": {"message": "high demand"}})
                    return _Resp()
        return C()
    monkeypatch.setattr(gemini, "_client", fake_client)
    assert gemini._call_gemini("prompt") == '{"summary": "hi"}'
    assert calls["n"] == 2


def test_503_twice_gives_friendly_message(monkeypatch):
    import time

    monkeypatch.setattr(time, "sleep", lambda s: None)

    def fake_client():
        class C:
            class models:
                @staticmethod
                def generate_content(*a, **k):
                    raise genai_errors.APIError(503, {"error": {"message": "high demand"}})
        return C()
    monkeypatch.setattr(gemini, "_client", fake_client)
    with pytest.raises(gemini.LLMError, match="Gemini is busy"):
        gemini._call_gemini("prompt")


def test_rest_call_parses_candidates(monkeypatch):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: _FakeResp(200, _rest_payload("hello")))
    assert gemini._call_gemini_rest("prompt") == "hello"


def test_scoring_empty_jd():
    out = scoring.compute_scores("Python developer", "Python developer", "")
    assert out == {
        "original_score": 0.0,
        "customized_score": 0.0,
        "matching_keywords": [],
        "missing_keywords": [],
        "skill_coverage": 0.0,
    }


def test_scoring_no_new_keys_leak():
    out = scoring.compute_scores("a b", "a b", "Python FastAPI")
    assert "_matching_original" not in out
    assert set(out) == {
        "original_score", "customized_score",
        "matching_keywords", "missing_keywords", "skill_coverage",
    }


def test_split_sections():
    text = "Name\n\nSKILLS\nPython, React\n\nEXPERIENCE\nEngineer 2022-"
    sections = split_sections(text)
    assert "python" in sections.get("skills", "").lower()
    assert "engineer" in sections.get("experience", "").lower()


def test_validate_rejects_wrong_magic_bytes():
    with pytest.raises(ValueError, match="not a valid PDF"):
        validate_file_bytes(b"hello world" * 10, "resume.pdf", 5 * 1024 * 1024)


def test_diff_detects_added_modified_removed():
    orig = "PROFESSIONAL SUMMARY\nOld summary line\nSKILLS\nPython"
    new = "PROFESSIONAL SUMMARY\nNew summary line\nSKILLS\nPython, React"
    changes = compute_changes(orig, new)
    assert any(c.change_type == "modified" and "New summary" in c.text for c in changes)
    assert any(c.change_type in ("added", "modified") and "React" in c.text for c in changes)
    assert changes[0].section in ("Professional Summary", "resume")


def test_diff_identical_text_is_empty():
    assert compute_changes("Same line\nSecond line", "Same line\nSecond line") == []


def test_diff_removed_line():
    changes = compute_changes("Keep this\nRemove this", "Keep this")
    assert any(c.change_type == "removed" and "Remove this" in c.text for c in changes)


def test_validate_rejects_oversized():
    with pytest.raises(ValueError, match="over the 5 MB limit"):
        validate_file_bytes(b"%PDF" + b"x" * (6 * 1024 * 1024), "resume.pdf", 5 * 1024 * 1024)
