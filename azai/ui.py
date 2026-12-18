"""Local AZAI UI + OpenAI-compatible HTTP.

Default bind 127.0.0.1:8860 (loopback). Optional --host for on-site LAN
(documented risk: spends the operator's keys). Self-contained CSS, no CDN,
no telemetry. Max POST body 1 MiB.
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from typing import Any
from urllib.parse import parse_qs, urlparse

from azai import __version__
from azai.config import (
    DEFAULT_MODEL,
    LAN_RISK,
    LIMITATION,
    MAX_BODY_BYTES,
    MODELS,
    MOTTO,
    SAMPLE_PROMPT,
    UI_HOST,
    UI_PORT,
)
from azai.jeeves import charter_card
from azai.mesh_llm import honesty_flags
from azai.debug import dlog, enabled as debug_enabled, status_payload
from azai.lamb import check_text
from azai.providers import provider_status
from azai.runtime import Runtime, models_payload

LOOPBACK = frozenset({"127.0.0.1", "localhost", "::1"})
WEB = files("azai") / "web"
MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


def openapi_spec(origin: str = "http://127.0.0.1:8860") -> dict[str, Any]:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "AZAI local runtime",
            "version": __version__,
            "summary": "True local AI: standalone ground-up J.E.E.V.E.S. local/mesh core. OpenAI-compatible. Not a hosted paid-key proxy. J.E.E.V.E.S. is not sovereign.",
            "description": (
                LIMITATION
                + " Ask Jeeves research assistant for site assistants "
                + "(especially https://www.azielcorpuslibrary.net/): POST /v1/chat/completions "
                + "with model=local and optional site_context (public record titles/summaries). "
                + "Persist nothing secret. Jeeves cannot modify scores. "
                + "Point other software at OPENAI_BASE_URL="
                + origin
                + "/v1 with a dummy key."
            ),
            "license": {"name": "Apache-2.0", "identifier": "Apache-2.0"},
            "contact": {"name": "Aziel Eliab", "url": "https://github.com/AzielEliab/azai"},
        },
        "servers": [{"url": origin}],
        "paths": {
            "/v1/health": {
                "get": {
                    "operationId": "azai_health",
                    "summary": "Liveness. Providers present (never keys). Runtime OPEN/SEALED.",
                    "responses": {"200": {"description": "ok"}},
                }
            },
            "/v1/models": {
                "get": {
                    "operationId": "azai_models",
                    "summary": "Lists local (ground-up J.E.E.V.E.S. core), mesh (AZNet/AZExchange/AzielTether/aziel-runtime FragGate), blend, gpt, grok, venice.",
                    "responses": {"200": {"description": "OpenAI-compat model list"}},
                }
            },
            "/v1/chat/completions": {
                "post": {
                    "operationId": "azai_chat",
                    "summary": "Ask Jeeves / J.E.E.V.E.S. research assistant (ground-up local/mesh core). Stream accepted, returned non-stream. Optional site_context for Corpus callers.",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "model": {"type": "string", "enum": list(MODELS), "default": DEFAULT_MODEL},
                                        "messages": {"type": "array"},
                                        "stream": {"type": "boolean"},
                                        "site_context": {
                                            "type": "array",
                                            "description": (
                                                "Optional retrieved public Corpus/Library records "
                                                "(title + summary). Adaptive hook as the library grows. "
                                                "Persist nothing secret. Jeeves cannot modify scores."
                                            ),
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "title": {"type": "string"},
                                                    "summary": {"type": "string"},
                                                },
                                            },
                                        },
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"200": {"description": "chat.completion"}},
                }
            },
            "/v1/receipts": {
                "get": {
                    "operationId": "azai_receipts",
                    "summary": "Append-only receipt chain.",
                    "responses": {"200": {"description": "receipts"}},
                }
            },
            "/v1/seal": {
                "post": {
                    "operationId": "azai_seal",
                    "summary": "Seal runtime. Jeeves locked.",
                    "responses": {"200": {"description": "sealed"}},
                }
            },
            "/v1/open": {
                "post": {
                    "operationId": "azai_open",
                    "summary": "Open a sealed runtime.",
                    "responses": {"200": {"description": "open"}},
                }
            },
            "/v1/integrity": {
                "get": {
                    "operationId": "azai_integrity",
                    "summary": "Peace / clarity / service + receipt chain health.",
                    "responses": {"200": {"description": "integrity"}},
                }
            },
            "/v1/lamb-check": {
                "post": {
                    "operationId": "azai_lamb_check",
                    "summary": "Run Lamb Lens (Peace → Clarity → Service) on {text} with examinable ethical reasoning. No provider call.",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "responses": {"200": {"description": "lamb"}},
                }
            },
            "/v1/import": {
                "post": {
                    "operationId": "azai_import",
                    "summary": "Import a .txt or JSON conversation. Replaces session transcript.",
                    "responses": {"200": {"description": "imported"}},
                }
            },
            "/v1/export": {
                "get": {
                    "operationId": "azai_export",
                    "summary": "Export chat + receipts as JSON or Markdown (?format=json|md).",
                    "responses": {"200": {"description": "export"}},
                }
            },
            "/v1/session": {
                "get": {
                    "operationId": "azai_session",
                    "summary": "Current session transcript.",
                    "responses": {"200": {"description": "session"}},
                }
            },
            "/v1/jeeves": {
                "get": {
                    "operationId": "azai_jeeves",
                    "summary": "Ask Jeeves research-assistant contract. Not sovereign. Not GPT. Corpus callers read this then POST /v1/chat/completions with site_context.",
                    "responses": {"200": {"description": "Ask Jeeves mode card"}},
                }
            },
            "/v1/charter": {
                "get": {
                    "operationId": "azai_charter",
                    "summary": "Canonical J.E.E.V.E.S. Charter verbatim, Lamb Lens Peace → Clarity → Service, and honesty flags.",
                    "responses": {"200": {"description": "J.E.E.V.E.S. charter"}},
                }
            },
            "/v1/evidence": {
                "get": {
                    "operationId": "azai_evidence",
                    "summary": "Open hash-chained lattice evidence trail for dissenting humans. Counts and fields come from the hash-covered payload.",
                    "responses": {"200": {"description": "evidence trail"}},
                }
            },
            "/v1/appeal": {
                "post": {
                    "operationId": "azai_appeal",
                    "summary": "Record an examinable human appeal, or an override when override_requested and human_confirmed are JSON true. receipt_hash must exist in the chain.",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "responses": {"200": {"description": "recorded"}, "400": {"description": "invalid input or unknown receipt_hash"}},
                }
            },
            "/v1/dissent": {
                "post": {
                    "operationId": "azai_dissent",
                    "summary": "Append an attributed dissenting human review to the lattice chain. receipt_hash must exist in the chain.",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "responses": {"200": {"description": "recorded"}, "400": {"description": "invalid input or unknown receipt_hash"}},
                }
            },
            "/v1/mesh/plan": {
                "post": {
                    "operationId": "azai_mesh_plan",
                    "summary": "Plan local vs AZNet/AZExchange/AzielTether/aziel-runtime FragGate compute sharding. required_ram_mb and required_compute_units must be non-negative integers. multi_node_hardware_live=false.",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "responses": {"200": {"description": "mesh plan"}, "400": {"description": "invalid required_ram_mb or required_compute_units"}},
                }
            },
        },
    }


def strict_json_bool(value: Any) -> bool:
    """True only for the JSON boolean ``true``. Strings such as "false" are False."""
    return value is True


def parse_non_negative_int(value: Any, default: int, name: str) -> int:
    """Parse an optional non-negative integer. Raises ValueError with a clean message."""
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a non-negative integer")
    if isinstance(value, int):
        parsed = value
    elif isinstance(value, float):
        if not value.is_integer():
            raise ValueError(f"{name} must be a non-negative integer")
        parsed = int(value)
    elif isinstance(value, str):
        text = value.strip()
        if not text.lstrip("+").isdigit():
            raise ValueError(f"{name} must be a non-negative integer")
        parsed = int(text)
    else:
        raise ValueError(f"{name} must be a non-negative integer")
    if parsed < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return parsed


class _State:
    def __init__(self, data_dir: str) -> None:
        self.runtime = Runtime(data_dir=data_dir)


def _web_bytes(name: str) -> bytes:
    return (WEB / name).read_bytes()


def make_server(
    host: str = UI_HOST,
    port: int = UI_PORT,
    data_dir: str | None = None,
) -> ThreadingHTTPServer:
    from azai.runtime import resolve_data_dir

    state = _State(str(resolve_data_dir(data_dir)))

    class Bound(Handler):
        pass

    Bound.state = state
    Bound.bind_host = host
    return ThreadingHTTPServer((host, port), Bound)


def serve(
    host: str = UI_HOST,
    port: int = UI_PORT,
    data_dir: str | None = None,
    emphasize_api: bool = False,
) -> None:
    httpd = make_server(host, port, data_dir=data_dir)
    bound_host, bound_port = httpd.server_address[:2]
    print(f"Open http://{bound_host}:{bound_port}/")
    if emphasize_api:
        print(f"Other software can use http://{bound_host}:{bound_port}/v1")
    if host not in LOOPBACK:
        print(LAN_RISK, file=sys.stderr)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()


class Handler(BaseHTTPRequestHandler):
    state: _State
    bind_host: str = UI_HOST

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        if debug_enabled():
            dlog("http", msg=(fmt % args))
        return

    def _send(self, status: int, body: bytes, content_type: str, extra: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Filename")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: Any) -> None:
        raw = json.dumps(payload, indent=2).encode("utf-8")
        self._send(status, raw, "application/json; charset=utf-8")

    def _read_raw(self) -> bytes | None:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n > MAX_BODY_BYTES:
            self._json(413, {"error": "payload too large", "max": MAX_BODY_BYTES})
            return None
        raw = self.rfile.read(n) if n else b""
        if len(raw) > MAX_BODY_BYTES:
            self._json(413, {"error": "payload too large", "max": MAX_BODY_BYTES})
            return None
        return raw

    def _read_json(self) -> dict[str, Any] | None:
        raw = self._read_raw()
        if raw is None:
            return None
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid json"})
            return None
        return data if isinstance(data, dict) else {}

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send(204, b"", "text/plain")

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        dlog("GET", path=path)
        if path in ("/", "/index.html"):
            self._send(200, _web_bytes("index.html"), MIME[".html"])
            return
        if path == "/style.css":
            self._send(200, _web_bytes("style.css"), MIME[".css"])
            return
        if path == "/app.js":
            self._send(200, _web_bytes("app.js"), MIME[".js"])
            return
        if path == "/openapi.json":
            host, port = self.server.server_address[:2]
            self._json(200, openapi_spec(f"http://{host}:{port}"))
            return
        if path == "/v1/health" or path == "/api/status":
            integ = self.state.runtime.integrity()
            status = provider_status()
            mesh_honesty = honesty_flags()
            payload = {
                "ok": True,
                "product": "azai",
                "version": __version__,
                "instrument": "Jeeves",
                "jeeves_layer": "ethics/assistant",
                "jeeves_mode": "ask_jeeves",
                "ask_jeeves": True,
                "jeeves_posture": "public-corpus",
                "jeeves_sovereign": False,
                "can_modify_scores": False,
                "corpus_library": "https://www.azielcorpuslibrary.net/",
                "local_ai": "local-core",
                "weights_required": False,
                "true_local_ai": True,
                "runtime": integ["runtime"],
                "jeeves": integ["jeeves"],
                "lamb": integ["lamb"],
                "integrity": integ["overall"],
                "providers": {k: {"present": v["present"]} for k, v in status.items()},
                "honesty": mesh_honesty,
                "limitation": LIMITATION,
                "motto": MOTTO,
                "sample_prompt": SAMPLE_PROMPT,
                "max_body": MAX_BODY_BYTES,
                "hosted_v1": "lamb-check-only",
                "openai_base_url": f"http://{self.server.server_address[0]}:{self.server.server_address[1]}/v1",
            }
            payload.update(status_payload())
            self._json(200, payload)
            return
        if path == "/v1/models":
            self._json(200, models_payload())
            return
        if path == "/v1/receipts" or path == "/api/receipts":
            self._json(
                200,
                {
                    "receipts": self.state.runtime.receipts.read(),
                    "verify": self.state.runtime.receipts.verify(),
                },
            )
            return
        if path == "/v1/integrity" or path == "/api/integrity":
            self._json(200, self.state.runtime.integrity())
            return
        if path in ("/v1/session", "/api/session"):
            self._json(200, {"messages": self.state.runtime.transcript()})
            return
        if path in ("/v1/jeeves", "/api/jeeves"):
            from azai.jeeves import mode_card

            self._json(200, mode_card())
            return
        if path in ("/v1/charter", "/api/charter"):
            self._json(200, charter_card())
            return
        if path in ("/v1/evidence", "/api/evidence"):
            self._json(200, self.state.runtime.evidence_trail())
            return
        if path in ("/v1/export", "/api/export"):
            fmt = (qs.get("format") or ["json"])[0].lower()
            if fmt in ("md", "markdown"):
                body = self.state.runtime.export_markdown().encode("utf-8")
                self._send(
                    200,
                    body,
                    "text/markdown; charset=utf-8",
                    extra={"Content-Disposition": 'attachment; filename="azai-chat.md"'},
                )
                return
            body = self.state.runtime.export_json().encode("utf-8")
            self._send(
                200,
                body,
                "application/json; charset=utf-8",
                extra={"Content-Disposition": 'attachment; filename="azai-chat.json"'},
            )
            return
        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        dlog("POST", path=path)
        body = self._read_json()
        if body is None:
            return
        if path in ("/v1/chat/completions", "/api/chat"):
            if path == "/api/chat" and "messages" not in body:
                body = {
                    "model": body.get("model") or DEFAULT_MODEL,
                    "messages": [{"role": "user", "content": body.get("message") or body.get("prompt") or ""}],
                }
            payload = self.state.runtime.openai_completion(body)
            status = 200
            if payload.get("error") and payload["error"].get("type") == "sealed":
                status = 423
            elif payload.get("error") and payload["error"].get("type") == "lamb_fail":
                status = 400
            self._json(status, payload)
            return
        if path in ("/v1/seal", "/api/seal"):
            self._json(200, self.state.runtime.seal(reason=str(body.get("reason") or "ui")))
            return
        if path in ("/v1/open", "/api/open"):
            self._json(200, self.state.runtime.open(reason=str(body.get("reason") or "ui")))
            return
        if path in ("/v1/lamb-check", "/v1/lamb_check", "/api/lamb-check"):
            text = str(body.get("text") or body.get("prompt") or "")
            self._json(200, check_text(text))
            return
        if path in ("/v1/import", "/api/import"):
            content = str(body.get("content") or body.get("text") or "")
            filename = str(body.get("filename") or body.get("name") or "import.txt")
            try:
                result = self.state.runtime.import_text(content, filename=filename)
            except ValueError as exc:
                self._json(400, {"ok": False, "error": str(exc)})
                return
            self._json(200, result)
            return
        if path in ("/v1/memory", "/api/memory"):
            self._json(
                200,
                self.state.runtime.remember(
                    str(body.get("text") or ""),
                    confirm=bool(body.get("confirm")),
                ),
            )
            return
        if path in ("/v1/appeal", "/api/appeal"):
            res = self.state.runtime.submit_appeal(
                receipt_hash=str(body.get("receipt_hash") or ""),
                reviewer=str(body.get("reviewer") or ""),
                reason=str(body.get("reason") or ""),
                override_requested=strict_json_bool(body.get("override_requested")),
                human_confirmed=strict_json_bool(body.get("human_confirmed")),
            )
            self._json(200 if res.get("ok") else 400, res)
            return
        if path in ("/v1/dissent", "/api/dissent"):
            res = self.state.runtime.submit_dissent(
                receipt_hash=str(body.get("receipt_hash") or ""),
                reviewer=str(body.get("reviewer") or ""),
                note=str(body.get("note") or ""),
                competing_explanation=str(body.get("competing_explanation") or ""),
            )
            self._json(200 if res.get("ok") else 400, res)
            return
        if path in ("/v1/mesh/plan", "/api/mesh/plan"):
            try:
                required_ram_mb = parse_non_negative_int(body.get("required_ram_mb"), 2048, "required_ram_mb")
                required_compute_units = parse_non_negative_int(
                    body.get("required_compute_units"), 4, "required_compute_units"
                )
            except ValueError as exc:
                self._json(400, {"ok": False, "error": str(exc)})
                return
            plan = self.state.runtime.plan_mesh(
                str(body.get("prompt") or ""),
                required_ram_mb=required_ram_mb,
                required_compute_units=required_compute_units,
            )
            self._json(200, plan)
            return
        self._json(404, {"error": "not found"})
