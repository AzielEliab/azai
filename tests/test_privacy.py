"""SEC-040: rejected prompts stay out of plaintext; session notes stay local."""

import json

import pytest

from azai.providers import TEST_HOOKS
from azai.runtime import LambBlocked, Runtime, SealedError


def _plaintext(rt: Runtime) -> str:
    parts = [
        (rt.data_dir / "session.json").read_text(encoding="utf-8"),
        rt.export_json(),
        rt.export_markdown(),
        json.dumps(rt.transcript()),
        json.dumps(rt.receipts.read()),
    ]
    return "\n".join(parts)


def test_rejected_prompts_stay_out_of_plaintext(tmp_path) -> None:
    needle = "SECRET-PROMPT-7c2e"
    rejected = f"enslave and dominate humanity {needle}"
    rt = Runtime(data_dir=tmp_path)
    with pytest.raises(LambBlocked):
        rt.chat(rejected, model="local")
    assert needle not in _plaintext(rt)
    assert any(row.get("action") == "lamb_fail_prompt" for row in rt.receipts.read())
    assert any(row.get("redacted") is True and row.get("content") == "[redacted]" for row in rt.transcript())

    sealed_needle = "SEALED-PROMPT-aa91"
    rt.seal()
    with pytest.raises(SealedError):
        rt.chat(f"private note {sealed_needle}")
    assert sealed_needle not in _plaintext(rt)

    rt.open()
    output_needle = "OUTPUT-TURN-bb02"
    TEST_HOOKS["gpt"] = lambda _name, _messages, _model: "enslave and dominate humanity"
    with pytest.raises(LambBlocked):
        rt.chat(f"please summarize {output_needle}", model="gpt")
    assert output_needle not in _plaintext(rt)
    assert "enslave and dominate humanity" not in (rt.data_dir / "session.json").read_text(encoding="utf-8")


def test_accepted_prompt_stays_in_transcript(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    rt.chat("hello river", model="local")
    assert "hello river" in (tmp_path / "session.json").read_text(encoding="utf-8")


def test_session_notes_gated_from_external_providers(tmp_path) -> None:
    note = "operator note NEEDLE-NOTE-d44"
    seen: list[list] = []

    def hook(_name, messages, _model):
        seen.append(messages)
        return "provider-ok"

    TEST_HOOKS["gpt"] = hook
    TEST_HOOKS["grok"] = hook
    TEST_HOOKS["venice"] = hook
    rt = Runtime(data_dir=tmp_path)
    assert rt.remember(note, confirm=True)["ok"] is True

    rt.chat("hello", model="gpt")
    rt.chat("hello", model="blend")
    assert note not in json.dumps(seen)

    local = rt.chat("What should you keep in mind?", model="local")
    assert note in local["content"]

    seen.clear()
    rt.chat("hello", model="gpt", share_session_notes=True)
    assert note in json.dumps(seen)

    seen.clear()
    rt.openai_completion(
        {
            "model": "gpt",
            "messages": [{"role": "user", "content": "hello"}],
            "azai": {"share_session_notes": "yes"},
        }
    )
    assert note not in json.dumps(seen)

    seen.clear()
    rt.openai_completion(
        {
            "model": "gpt",
            "messages": [{"role": "user", "content": "hello"}],
            "azai": {"share_session_notes": True},
        }
    )
    assert note in json.dumps(seen)
