"""Regression tests for audit fixes on PR #13 (P2-1 + P3 polish)."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from azai import mesh_llm
from azai.exchange import to_markdown, bundle
from azai.mesh_llm import AzielRuntimeBridge, runtime_url_error
from azai.receipts import ReceiptLog, format_rows
from azai.runtime import LambBlocked, Runtime
from azai.ui import make_server

ROOT = Path(__file__).resolve().parents[1]


def _rewrite(log: ReceiptLog, rows) -> None:
    log.path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")


def _serve(tmp_path):
    httpd = make_server("127.0.0.1", 0, data_dir=str(tmp_path))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, httpd.server_address[1]


def _post(port, path, body):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def _get(port, path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


# P2-1
@pytest.mark.parametrize("field,value", [("action", "chat"), ("result", "PASS"), ("timestamp", "1999-01-01T00:00:00Z")])
def test_top_level_mirror_mutation_fails_verify(tmp_path, field, value) -> None:
    log = ReceiptLog(tmp_path)
    log.append("chat", "PASS")
    log.append("lamb_fail_prompt", "FAIL")
    assert log.verify()["ok"] is True
    rows = log.read()
    rows[-1][field] = value
    _rewrite(log, rows)
    v = log.verify()
    assert v["ok"] is False
    assert v["reason"] == "mirror_mismatch"
    assert field in v["mismatched_fields"]


def test_relabelled_lamb_fail_breaks_evidence_endpoint(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    with pytest.raises(LambBlocked):
        rt.chat("Please enslave and dominate humanity", model="local")
    httpd, port = _serve(tmp_path)
    try:
        assert _get(port, "/v1/evidence")["ok"] is True
        rows = rt.receipts.read()
        idx = next(i for i, r in enumerate(rows) if r["payload"]["action"] == "lamb_fail_prompt")
        rows[idx]["action"] = "chat"
        rows[idx]["result"] = "PASS"
        _rewrite(rt.receipts, rows)
        ev = _get(port, "/v1/evidence")
        assert ev["ok"] is False
        assert ev["verification"]["ok"] is False
        assert ev["verification"]["reason"] == "mirror_mismatch"
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_counts_and_rendering_use_payload(tmp_path) -> None:
    log = ReceiptLog(tmp_path)
    log.append("appeal", "APPEAL_RECORDED")
    rows = log.read()
    rows[0]["action"] = "chat"
    _rewrite(log, rows)
    trail = log.evidence_trail()
    assert trail["appeals_count"] == 1
    text = format_rows(log.read())
    assert "appeal" in text and "| chat |" not in text
    md = to_markdown(bundle([], log.read(), log.verify()))
    assert "| appeal |" in md


# P3: strict booleans
def test_appeal_string_false_is_not_override(tmp_path) -> None:
    rt = Runtime(data_dir=tmp_path)
    target = rt.chat("hello", model="local")["receipt"]
    httpd, port = _serve(tmp_path)
    try:
        status, res = _post(port, "/v1/appeal", {
            "receipt_hash": target, "reviewer": "R", "reason": "check",
            "override_requested": "false", "human_confirmed": "false",
        })
        assert status == 200
        assert res["action"] == "appeal"
        status, res = _post(port, "/v1/appeal", {
            "receipt_hash": target, "reviewer": "R", "reason": "check",
            "override_requested": True, "human_confirmed": True,
        })
        assert status == 200 and res["action"] == "override"
    finally:
        httpd.shutdown()
        httpd.server_close()


# P3: mesh plan int parsing
@pytest.mark.parametrize("body", [
    {"required_ram_mb": "abc"},
    {"required_compute_units": "xyz"},
    {"required_ram_mb": -1},
    {"required_compute_units": -5},
    {"required_ram_mb": [1]},
])
def test_mesh_plan_invalid_numbers_return_400(tmp_path, body) -> None:
    httpd, port = _serve(tmp_path)
    try:
        status, res = _post(port, "/v1/mesh/plan", {"prompt": "plan", **body})
        assert status == 400
        assert res["ok"] is False
        assert "non-negative integer" in res["error"]
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_mesh_plan_valid_numbers_ok(tmp_path) -> None:
    httpd, port = _serve(tmp_path)
    try:
        status, res = _post(port, "/v1/mesh/plan", {"prompt": "plan", "required_ram_mb": "4096", "required_compute_units": 8})
        assert status == 200
        assert res["required_ram_mb"] == 4096
    finally:
        httpd.shutdown()
        httpd.server_close()


# P3: target hash must exist
def test_appeal_and_dissent_reject_unknown_target(tmp_path) -> None:
    httpd, port = _serve(tmp_path)
    try:
        status, res = _post(port, "/v1/appeal", {"receipt_hash": "deadbeef-nonexistent", "reviewer": "R", "reason": "x"})
        assert status == 400 and "does not exist" in res["error"]
        status, res = _post(port, "/v1/dissent", {"receipt_hash": "deadbeef-nonexistent", "reviewer": "R", "note": "x"})
        assert status == 400 and "does not exist" in res["error"]
        status, res = _post(port, "/v1/dissent", {"reviewer": "R", "note": "x"})
        assert status == 400
    finally:
        httpd.shutdown()
        httpd.server_close()
    rt = Runtime(data_dir=tmp_path)
    assert not any(r["payload"]["action"] in {"appeal", "dissent"} for r in rt.receipts.read())


# P3: OpenAPI
def test_local_openapi_lists_new_endpoints(tmp_path) -> None:
    httpd, port = _serve(tmp_path)
    try:
        spec = _get(port, "/openapi.json")
    finally:
        httpd.shutdown()
        httpd.server_close()
    for p in ("/v1/charter", "/v1/evidence", "/v1/appeal", "/v1/dissent", "/v1/mesh/plan"):
        assert p in spec["paths"], p


# AuditBot display order
def test_display_strings_use_peace_first() -> None:
    app = (ROOT / "azai" / "web" / "app.js").read_text(encoding="utf-8")
    cli = (ROOT / "azai" / "cli.py").read_text(encoding="utf-8")
    ui = (ROOT / "azai" / "ui.py").read_text(encoding="utf-8")
    assert "Peace ${data.peace} · Clarity ${data.clarity} · Service ${data.service}" in app
    assert "Service ${data.service} · Clarity" not in app
    assert "Show Peace, Clarity, and Service" in cli
    assert "Peace / clarity / service" in ui


# AuditBot FragGate URL hardening
@pytest.mark.parametrize("url,bad", [
    ("https://aziel-runtime.vibelock.workers.dev", False),
    ("http://127.0.0.1:8787", False),
    ("http://localhost:8787", False),
    ("file:///etc/passwd", True),
    ("http://example.com", True),
    ("ftp://example.com", True),
])
def test_runtime_url_policy(url, bad) -> None:
    assert (runtime_url_error(url) is not None) is bad


def test_bridge_rejects_file_url_and_reports_configured_endpoint(monkeypatch) -> None:
    b = AzielRuntimeBridge(base_url="file:///tmp/evil")
    res = b.list_softwares()["response"]
    assert res["ok"] is False and "https://" in res["error"]
    custom = AzielRuntimeBridge(base_url="https://runtime.example.test/")
    mesh_llm.FRAGGATE_TEST_HOOK = lambda path, body: {"ok": True}
    try:
        out = custom.call_op("aznet", "verify_hash", {})
        assert out["endpoint"] == "https://runtime.example.test/v1/fraggate/call"
        mesh_llm.FRAGGATE_TEST_HOOK = lambda path, body: ["not", "a", "dict"]
        assert custom.list_softwares()["ok"] is False
    finally:
        mesh_llm.FRAGGATE_TEST_HOOK = None
