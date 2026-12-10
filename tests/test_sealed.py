"""Sealed runtime blocks chat; receipts remain readable."""

import pytest

from azai.runtime import Runtime, SealedError


def test_sealed_blocks_chat(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    rt.seal(reason="test")
    with pytest.raises(SealedError):
        rt.chat("hello")
    rows = rt.receipts.read()
    assert any(r["action"] == "seal" for r in rows)
    assert any(r["action"] == "chat_blocked" for r in rows)


def test_open_allows_chat_again(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    rt.seal()
    rt.open()
    out = rt.chat("hello", model="local")
    assert "Jeeves" in out["content"]
    assert out["model"] == "local"


def test_openai_sealed_json_shape(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    rt.seal()
    payload = rt.openai_completion({"model": "local", "messages": [{"role": "user", "content": "hi"}]})
    assert "error" in payload
    assert payload["error"]["type"] == "sealed"


def test_malformed_sealed_state_fails_closed(tmp_path) -> None:
    """SEC-039: unreadable sealed-state stays sealed across restart."""
    rt = Runtime(data_dir=tmp_path)
    rt.seal(reason="test")
    state_path = tmp_path / "runtime.json"
    assert state_path.read_text(encoding="utf-8")
    corrupt = "{this is not json"
    state_path.write_text(corrupt, encoding="utf-8")

    reloaded = Runtime(data_dir=tmp_path)
    assert reloaded.sealed is True
    integ = reloaded.integrity()
    assert integ["runtime"] == "SEALED"
    assert integ["state_unreadable"] is True
    with pytest.raises(SealedError):
        reloaded.chat("hello after corruption")
    # Loading must not rewrite the unreadable file as unsealed.
    assert state_path.read_text(encoding="utf-8") == corrupt

    assert reloaded.open(reason="operator recovery")["sealed"] is False
    assert Runtime(data_dir=tmp_path).sealed is False

    state_path.write_bytes(b"\xff\xfesealed?")
    garbled = Runtime(data_dir=tmp_path)
    assert garbled.sealed is True
    assert state_path.read_bytes() == b"\xff\xfesealed?"


def test_non_boolean_seal_flag_fails_closed(tmp_path) -> None:
    """SEC-039: a seal flag that is not a boolean is not treated as unsealed."""
    rt = Runtime(data_dir=tmp_path)
    rt.seal()
    state_path = tmp_path / "runtime.json"
    for payload in ('{"sealed": null}', '{"sealed": 0}', '{"sealed": "false"}', "[]", "false"):
        state_path.write_text(payload, encoding="utf-8")
        reloaded = Runtime(data_dir=tmp_path)
        assert reloaded.sealed is True, payload
        with pytest.raises(SealedError):
            reloaded.chat("hello")


def test_readable_unsealed_state_stays_open(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    assert rt.sealed is False
    reloaded = Runtime(data_dir=tmp_path)
    assert reloaded.sealed is False
    assert reloaded.integrity()["state_unreadable"] is False
    assert reloaded.chat("hello", model="local")["model"] == "local"
