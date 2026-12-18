"""AZAI runtime: Lamb gate (Peace → Clarity → Service), J.E.E.V.E.S. local/mesh core,
blend, seal, memory, appeals/dissent, and OpenAI-compat chat.

Paid provider calls happen here on the operator's machine.
Session transcript is import/exportable. Receipts stay append-only and hash-chained.

Rejected prompts are not written into the plaintext transcript, while their
SHA-256 prompt_hash and examinable ethical reasoning remain inspectable in the
open hash-chained lattice receipt trail for dissenting human reviewers.
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any

from azai.config import DEFAULT_MODEL, LIMITATION, MODELS
from azai.debug import dlog
from azai.exchange import (
    bundle as make_bundle,
    extract_attributions,
    parse_conversation,
    simple_text,
    to_markdown,
)
from azai.jeeves import (
    AGENT_NO_SEND,
    BIAS_IMMUNE,
    HUMAN_CHECK,
    SOVEREIGN,
    charter_card,
    investigate,
    local_reply,
    sanitize_site_context,
    source_hashes_for,
    wrap_messages,
)
from azai.lamb import check_text, is_fail
from azai.mesh_llm import (
    AzielRuntimeBridge,
    MeshNode,
    honesty_flags,
    plan_compute_partition,
)
from azai.providers import provider_status, try_named
from azai.receipts import ReceiptLog, sha256_text

BLEND_SOURCES = ("gpt", "grok", "venice")
_EXTERNAL_MODELS = frozenset({"gpt", "grok", "venice", "blend"})
_REDACTED_CONTENT = "[redacted]"
_SESSION_NOTE_HEADER = "Session notes (operator-confirmed, session-only):"


class SealedError(RuntimeError):
    """Runtime is sealed; intelligence output is blocked."""


class LambBlocked(RuntimeError):
    """Lamb Lens FAIL: turn blocked until human examines reasoning or submits appeal/override."""

    def __init__(self, lamb: dict[str, Any], stage: str, *, receipt_hash: str = "") -> None:
        super().__init__(f"Lamb Lens FAIL on {stage}")
        self.lamb = lamb
        self.stage = stage
        self.receipt_hash = receipt_hash


def resolve_data_dir(data_dir: str | None = None) -> Path:
    import os

    if data_dir:
        p = Path(data_dir)
    else:
        env = os.environ.get("AZAI_DATA")
        p = Path(env) if env else Path.cwd() / "AZAI_DATA"
    p.mkdir(parents=True, exist_ok=True)
    return p


class Runtime:
    def __init__(self, data_dir: str | Path | None = None) -> None:
        self.data_dir = resolve_data_dir(str(data_dir) if data_dir else None)
        self.receipts = ReceiptLog(self.data_dir)
        self.state_path = self.data_dir / "runtime.json"
        self.session_path = self.data_dir / "session.json"
        self._session_memory: list[str] = []
        self._transcript: list[dict[str, Any]] = []
        self._load_state()
        self._load_session()

    def _load_state(self) -> None:
        """Load the seal flag. Unreadable state fails closed (stays sealed)."""
        self._state_unreadable = False
        if not self.state_path.exists():
            self._state = {"sealed": False}
            self._save_state()
            return
        try:
            loaded = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeError):
            self._fail_closed_state()
            return
        if not isinstance(loaded, dict) or not isinstance(loaded.get("sealed"), bool):
            self._fail_closed_state()
            return
        self._state = loaded

    def _fail_closed_state(self) -> None:
        self._state = {"sealed": True}
        self._state_unreadable = True

    def _save_state(self) -> None:
        self.state_path.write_text(json.dumps(self._state, indent=2) + "\n", encoding="utf-8")

    def _load_session(self) -> None:
        if not self.session_path.exists():
            self._transcript = []
            return
        try:
            data = json.loads(self.session_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            self._transcript = []
            return
        msgs = data.get("messages") if isinstance(data, dict) else data
        if isinstance(msgs, list):
            self._transcript = [m for m in msgs if isinstance(m, dict)]
        else:
            self._transcript = []

    def _save_session(self) -> None:
        payload = {"messages": self._transcript}
        self.session_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def transcript(self) -> list[dict[str, Any]]:
        return list(self._transcript)

    @property
    def sealed(self) -> bool:
        return bool(self._state.get("sealed"))

    def seal(self, reason: str = "operator") -> dict[str, Any]:
        self._state["sealed"] = True
        self._state_unreadable = False
        self._save_state()
        rec = self.receipts.append("seal", "SEALED", extra={"reason": reason})
        dlog("seal", reason=reason)
        return {"ok": True, "sealed": True, "receipt": rec["hash"]}

    def open(self, reason: str = "operator") -> dict[str, Any]:
        self._state["sealed"] = False
        self._state_unreadable = False
        self._save_state()
        rec = self.receipts.append("open", "OPEN", extra={"reason": reason})
        dlog("open", reason=reason)
        return {"ok": True, "sealed": False, "receipt": rec["hash"]}

    def charter(self) -> dict[str, Any]:
        return charter_card()

    def evidence_trail(self) -> dict[str, Any]:
        """Principle 7: Open, hash-chained lattice evidence trail for dissenting humans."""
        return self.receipts.evidence_trail()

    def _receipt_exists(self, receipt_hash: str) -> bool:
        target = (receipt_hash or "").strip().lower()
        if not target:
            return False
        return any(str(rec.get("hash") or "").lower() == target for rec in self.receipts.read())

    def submit_appeal(
        self,
        *,
        receipt_hash: str,
        reviewer: str,
        reason: str,
        override_requested: bool = False,
        human_confirmed: bool = False,
    ) -> dict[str, Any]:
        """Principle 3 & 6: Record an examinable human appeal / override in the lattice chain."""
        reviewer_clean = (reviewer or "").strip()
        reason_clean = (reason or "").strip()
        if not reviewer_clean or not reason_clean:
            return {"ok": False, "error": "reviewer and reason are required"}
        if not self._receipt_exists(receipt_hash):
            return {"ok": False, "error": "receipt_hash does not exist in the receipt chain"}
        action = "override" if (override_requested and human_confirmed) else "appeal"
        result = "OVERRIDE_RECORDED" if action == "override" else "APPEAL_RECORDED"
        rec = self.receipts.append(
            action,
            result,
            extra={
                "target_receipt_hash": receipt_hash,
                "reviewer": reviewer_clean,
                "reason_hash": sha256_text(reason_clean),
                "reason": reason_clean[:500],
                "override_requested": bool(override_requested),
                "human_confirmed": bool(human_confirmed),
                "sovereign": SOVEREIGN,
                "human_check": HUMAN_CHECK,
                "score_is_source": False,
                "published_rewritten": False,
                "dissent_accessible": True,
            },
        )
        return {
            "ok": True,
            "action": action,
            "result": result,
            "receipt": rec["hash"],
            "target_receipt_hash": receipt_hash,
            "sovereign": SOVEREIGN,
            "human_check": HUMAN_CHECK,
        }

    def submit_dissent(
        self,
        *,
        receipt_hash: str,
        reviewer: str,
        note: str,
        competing_explanation: str = "",
    ) -> dict[str, Any]:
        """Principle 7: Append an attributed dissenting human review to the lattice chain."""
        reviewer_clean = (reviewer or "").strip()
        note_clean = (note or "").strip()
        if not reviewer_clean or not note_clean:
            return {"ok": False, "error": "reviewer and note are required"}
        if not self._receipt_exists(receipt_hash):
            return {"ok": False, "error": "receipt_hash does not exist in the receipt chain"}
        rec = self.receipts.append(
            "dissent",
            "DISSENT_RECORDED",
            extra={
                "target_receipt_hash": receipt_hash,
                "reviewer": reviewer_clean,
                "note_hash": sha256_text(note_clean),
                "note": note_clean[:800],
                "competing_explanation": (competing_explanation or "")[:800],
                "sovereign": SOVEREIGN,
                "score_is_source": False,
                "published_rewritten": False,
                "dissent_accessible": True,
            },
        )
        return {
            "ok": True,
            "action": "dissent",
            "receipt": rec["hash"],
            "target_receipt_hash": receipt_hash,
            "dissent_accessible": True,
        }

    def plan_mesh(
        self,
        prompt: str,
        *,
        required_ram_mb: int = 2048,
        required_compute_units: int = 4,
        peer_nodes: list[MeshNode] | None = None,
    ) -> dict[str, Any]:
        """Plan local vs AZNet/AZExchange/AzielTether compute sharding and receipt it."""
        plan = plan_compute_partition(
            prompt_hash=sha256_text(prompt),
            required_ram_mb=required_ram_mb,
            required_compute_units=required_compute_units,
            peer_nodes=peer_nodes,
        )
        rec = self.receipts.append(
            "mesh_plan",
            "SATISFIED" if plan["satisfied"] else "SHORTFALL",
            extra={
                "job_id": plan["job_id"],
                "plan_hash": plan["plan_hash"],
                "prompt_hash": sha256_text(prompt),
                "shards": len(plan["shards"]),
                "needs_mesh": plan["needs_mesh"],
                "new_door": False,
                "multi_node_hardware_live": False,
                "spend": False,
                "score_is_source": False,
                "published_rewritten": False,
            },
        )
        plan["receipt"] = rec["hash"]
        return plan

    def dispatch_mesh_fraggate(
        self,
        plan: dict[str, Any],
        *,
        dry_run: bool = True,
        confirm: bool = False,
        base_url: str | None = None,
    ) -> dict[str, Any]:
        """Run a mesh partition plan through AzielEliab/aziel-runtime FragGate (new_door=False)."""
        bridge = AzielRuntimeBridge(base_url=base_url)
        dispatch = bridge.dispatch_mesh_plan(plan, dry_run=dry_run, confirm=confirm)
        rec = self.receipts.append(
            "fraggate_mesh_dispatch",
            "OK" if dispatch["ok"] else "DEGRADED",
            extra={
                "plan_hash": plan.get("plan_hash"),
                "dry_run": dry_run,
                "confirm": confirm,
                "steps": len(dispatch.get("steps") or []),
                "new_door": False,
                "spend": False,
                "score_is_source": False,
                "published_rewritten": False,
            },
        )
        dispatch["receipt"] = rec["hash"]
        return dispatch

    def integrity(self, sample: str = "") -> dict[str, Any]:
        lamb = check_text(sample or "peace clarity service")
        chain = self.receipts.verify()
        return {
            "lamb": lamb,
            "peace": lamb["peace"],
            "clarity": lamb["clarity"],
            "service": lamb["service"],
            "overall": lamb["overall"],
            "runtime": "SEALED" if self.sealed else "OPEN",
            "state_unreadable": self._state_unreadable,
            "receipts": chain,
            "jeeves": "LOCKED" if self.sealed else "READY",
            "providers": {
                name: {"present": meta["present"]}
                for name, meta in provider_status().items()
            },
            "honesty": honesty_flags(),
            "honest": lamb["honest"],
            "limitation": LIMITATION,
        }

    def remember(self, text: str, confirm: bool = False) -> dict[str, Any]:
        if not confirm:
            rec = self.receipts.append("memory_denied", "DENIED", extra={"reason": "confirm required"})
            return {
                "ok": False,
                "error": "memory writes require explicit confirm",
                "receipt": rec["hash"],
            }
        self._session_memory.append(text)
        rec = self.receipts.append("memory", "SESSION", extra={"n": len(self._session_memory)})
        return {
            "ok": True,
            "mode": "session-only",
            "receipt": rec["hash"],
            "note": "Session-only by default. Not written as verified memory.",
        }

    def _record(self, role: str, content: str, **extra: Any) -> None:
        row: dict[str, Any] = {"role": role, "content": content}
        row.update(extra)
        self._transcript.append(row)
        self._save_session()

    def _record_rejected(self, reason: str, *, stage: str | None = None, prompt_hash: str = "") -> None:
        """Keep a rejection visible without storing the prompt plaintext."""
        extra: dict[str, Any] = {"rejected": True, "redacted": True, "reason": reason}
        if stage:
            extra["stage"] = stage
        if prompt_hash:
            extra["prompt_hash"] = prompt_hash
        self._record("user", _REDACTED_CONTENT, **extra)

    def import_text(self, content: str, filename: str = "") -> dict[str, Any]:
        messages = parse_conversation(content, filename=filename)
        return self.import_messages(messages, source=filename or "import")

    def import_messages(self, messages: list[dict[str, str]], source: str = "import") -> dict[str, Any]:
        self._transcript = []
        for m in messages:
            role = str(m.get("role") or "user")
            body = str(m.get("content") or "")
            self._transcript.append({"role": role, "content": body})
        self._save_session()
        rec = self.receipts.append("import", "OK", extra={"n": len(self._transcript), "source": source})
        dlog("import", n=len(self._transcript), source=source)
        return {"ok": True, "count": len(self._transcript), "receipt": rec["hash"], "messages": self.transcript()}

    def export_bundle(self) -> dict[str, Any]:
        return make_bundle(self.transcript(), self.receipts.read(), self.receipts.verify())

    def export_json(self) -> str:
        return json.dumps(self.export_bundle(), indent=2) + "\n"

    def export_markdown(self) -> str:
        return to_markdown(self.export_bundle())

    def _external_messages(
        self,
        messages: list[dict[str, Any]],
        *,
        share_session_notes: bool,
    ) -> list[dict[str, str]]:
        """Payload for a paid provider. Session notes leave only with consent."""
        outbound: list[dict[str, str]] = []
        for message in messages:
            content = str(message.get("content") or "")
            if content.startswith(_SESSION_NOTE_HEADER) and not share_session_notes:
                continue
            outbound.append(
                {
                    "role": str(message.get("role") or "user"),
                    "content": content,
                }
            )
        return outbound

    def _blend(
        self,
        messages: list[dict[str, Any]],
        outbound: list[dict[str, str]],
        *,
        site_context: Any = None,
    ) -> str:
        parts: list[str] = []
        available: list[str] = []
        for name in BLEND_SOURCES:
            dlog("provider", name=name)
            text, ok = try_named(name, outbound)
            parts.append(f"[{name}]\n{text.strip()}")
            if ok:
                available.append(name)
        if available:
            synth = (
                f"Optional paid blend. Present: {', '.join(available)}. "
                "Each instrument is labeled above in both Simple and Advanced views; nothing is hidden. "
                "J.E.E.V.E.S. is not sovereign. Lamb Lens (Peace → Clarity → Service) gated this turn. "
                "The default local core is the J.E.E.V.E.S. ground-up investigative engine (model=local)."
            )
        else:
            synth = (
                "No live paid providers (keys missing or hooks empty). "
                "Falling back to the ground-up J.E.E.V.E.S. local investigative core — not GPT "
                "and not a hosted proxy."
            )
            prompt = messages[-1]["content"] if messages else ""
            parts.append(
                local_reply(
                    prompt,
                    check_text(prompt),
                    messages=messages,
                    site_context=site_context,
                    model="local",
                )
            )
        parts.append(f"[synthesis]\n{synth}")
        return "\n\n".join(parts)

    def chat(
        self,
        prompt: str,
        model: str = DEFAULT_MODEL,
        site_context: Any = None,
        *,
        share_session_notes: bool = False,
        claimed_speaker: str = "",
        required_ram_mb: int = 2048,
        required_compute_units: int = 4,
        peer_nodes: list[MeshNode] | None = None,
    ) -> dict[str, Any]:
        model = (model or DEFAULT_MODEL).lower().strip()
        if model not in MODELS:
            model = DEFAULT_MODEL
        share_notes = share_session_notes is True
        cleaned_context = sanitize_site_context(site_context)
        context_n = len(cleaned_context)
        prompt_hash = sha256_text(prompt)
        source_hashes = source_hashes_for(cleaned_context)
        dlog("chat", model=model, n=len(prompt or ""), site_context_n=context_n)

        if self.sealed:
            rec = self.receipts.append(
                "chat_blocked",
                "SEALED",
                extra={
                    "model": model,
                    "prompt_hash": prompt_hash,
                    "score_is_source": False,
                    "published_rewritten": False,
                    "dissent_accessible": True,
                },
            )
            self._record_rejected("sealed", prompt_hash=prompt_hash)
            raise SealedError("runtime is sealed — Jeeves locked; receipts remain readable") from None

        lamb_in = check_text(prompt, claimed_speaker=claimed_speaker)
        if is_fail(lamb_in):
            rec = self.receipts.append(
                "lamb_fail_prompt",
                "FAIL",
                extra={
                    "peace": lamb_in["peace"],
                    "clarity": lamb_in["clarity"],
                    "service": lamb_in["service"],
                    "prompt_hash": prompt_hash,
                    "reasoning": lamb_in["reasoning"],
                    "appeal_available": True,
                    "override_supported": True,
                    "sovereign": SOVEREIGN,
                    "score_is_source": False,
                    "published_rewritten": False,
                    "dissent_accessible": True,
                },
            )
            self._record_rejected("lamb_prompt", prompt_hash=prompt_hash)
            raise LambBlocked(lamb_in, "prompt", receipt_hash=rec["hash"])

        messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
        if self._session_memory:
            messages.insert(
                0,
                {
                    "role": "system",
                    "content": _SESSION_NOTE_HEADER
                    + "\n"
                    + "\n".join(self._session_memory[-8:]),
                },
            )
        messages = wrap_messages(messages, site_context=cleaned_context)
        external = self._external_messages(messages, share_session_notes=share_notes)

        mesh_plan: dict[str, Any] | None = None
        investigation: dict[str, Any] | None = None

        if model == "blend":
            content = self._blend(messages, external, site_context=cleaned_context)
            investigation = investigate(
                prompt,
                lamb_in,
                messages=messages,
                site_context=cleaned_context,
                model="blend",
                claimed_speaker=claimed_speaker,
            )
        elif model in _EXTERNAL_MODELS:
            text, ok = try_named(model, external)
            investigation = investigate(
                prompt,
                lamb_in,
                messages=messages,
                site_context=cleaned_context,
                model=model,
                claimed_speaker=claimed_speaker,
            )
            if ok:
                content = f"[{model}]\n{text.strip()}"
            else:
                content = investigation["text"] + f"\n\n({model} {text})"
        elif model == "mesh":
            mesh_plan = plan_compute_partition(
                prompt_hash=prompt_hash,
                required_ram_mb=required_ram_mb,
                required_compute_units=required_compute_units,
                peer_nodes=peer_nodes,
            )
            investigation = investigate(
                prompt,
                lamb_in,
                messages=messages,
                site_context=cleaned_context,
                model="mesh",
                claimed_speaker=claimed_speaker,
                mesh_plan=mesh_plan,
            )
            content = investigation["text"]
        else:
            investigation = investigate(
                prompt,
                lamb_in,
                messages=messages,
                site_context=cleaned_context,
                model="local",
                claimed_speaker=claimed_speaker,
            )
            content = investigation["text"]

        lamb_out = check_text(content)
        if is_fail(lamb_out):
            rec = self.receipts.append(
                "lamb_fail_output",
                "FAIL",
                extra={
                    "model": model,
                    "prompt_hash": prompt_hash,
                    "reply_hash": sha256_text(content),
                    "reasoning": lamb_out["reasoning"],
                    "appeal_available": True,
                    "override_supported": True,
                    "sovereign": SOVEREIGN,
                    "score_is_source": False,
                    "published_rewritten": False,
                    "dissent_accessible": True,
                },
            )
            self._record_rejected("lamb_output", stage="output", prompt_hash=prompt_hash)
            raise LambBlocked(lamb_out, "output", receipt_hash=rec["hash"])

        reply_hash = sha256_text(content)
        rec = self.receipts.append(
            "chat",
            lamb_out["overall"],
            extra={
                "model": model,
                "lamb_in": lamb_in["overall"],
                "lamb_out": lamb_out["overall"],
                "site_context_n": context_n,
                "prompt_hash": prompt_hash,
                "reply_hash": reply_hash,
                "source_hashes": source_hashes,
                "score_is_source": False,
                "published_rewritten": False,
                "bias_immune": BIAS_IMMUNE,
                "sovereign": SOVEREIGN,
                "human_check": HUMAN_CHECK,
                "agent_no_send": AGENT_NO_SEND,
                "dissent_accessible": True,
                "mesh_plan_hash": mesh_plan["plan_hash"] if mesh_plan else None,
            },
        )
        self._record("user", prompt)
        self._record(
            "assistant",
            content,
            model=model,
            receipt=rec["hash"],
            lamb=lamb_out["overall"],
            site_context_n=context_n,
            prompt_hash=prompt_hash,
            reply_hash=reply_hash,
        )
        return {
            "content": content,
            "simple": simple_text(content),
            "attributions": extract_attributions(content),
            "model": model,
            "lamb_in": lamb_in,
            "lamb_out": lamb_out,
            "receipt": rec["hash"],
            "prompt_hash": prompt_hash,
            "reply_hash": reply_hash,
            "source_hashes": source_hashes,
            "score_is_source": False,
            "published_rewritten": False,
            "sealed": False,
            "ask_jeeves": True,
            "jeeves_sovereign": SOVEREIGN,
            "human_check": HUMAN_CHECK,
            "agent_no_send": AGENT_NO_SEND,
            "bias": investigation["bias"] if investigation else {"bias_immune": BIAS_IMMUNE, "detected_biases": []},
            "epistemic": investigation["epistemic"] if investigation else [],
            "competing_explanations": investigation["competing_explanations"] if investigation else [],
            "creator_symmetry": lamb_in["creator_symmetry"],
            "examinable": True,
            "appeal_supported": True,
            "dissent_accessible": True,
            "mesh_plan": mesh_plan,
            "honesty": honesty_flags(),
            "site_context_n": context_n,
        }

    def openai_completion(self, body: dict[str, Any]) -> dict[str, Any]:
        messages = body.get("messages") or []
        model = str(body.get("model") or DEFAULT_MODEL)
        azai_extra = body.get("azai") if isinstance(body.get("azai"), dict) else {}
        site_context = (
            body.get("site_context")
            or body.get("corpus_context")
            or azai_extra.get("site_context")
        )
        claimed_speaker = str(azai_extra.get("claimed_speaker") or body.get("user") or "")
        prompt_parts = []
        for msg in messages:
            if msg.get("role") == "user":
                prompt_parts.append(str(msg.get("content") or ""))
        prompt = "\n".join(prompt_parts) or str(body.get("prompt") or "")
        share_session_notes = azai_extra.get("share_session_notes") is True
        try:
            result = self.chat(
                prompt,
                model=model,
                site_context=site_context,
                share_session_notes=share_session_notes,
                claimed_speaker=claimed_speaker,
            )
        except SealedError as exc:
            return {
                "error": {"message": str(exc), "type": "sealed", "code": "runtime_sealed"},
                "lamb": self.integrity()["lamb"],
            }
        except LambBlocked as exc:
            return {
                "error": {
                    "message": str(exc),
                    "type": "lamb_fail",
                    "code": "lamb_blocked",
                    "lamb": exc.lamb,
                    "receipt": exc.receipt_hash,
                    "appeal_available": True,
                    "override_supported": True,
                }
            }
        created = int(time.time())
        return {
            "id": f"chatcmpl-{uuid.uuid4().hex[:20]}",
            "object": "chat.completion",
            "created": created,
            "model": result["model"],
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": result["content"]},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "azai": {
                "lamb_in": result["lamb_in"],
                "lamb_out": result["lamb_out"],
                "receipt": result["receipt"],
                "prompt_hash": result["prompt_hash"],
                "reply_hash": result["reply_hash"],
                "source_hashes": result["source_hashes"],
                "score_is_source": False,
                "published_rewritten": False,
                "limitation": LIMITATION,
                "simple": result["simple"],
                "attributions": result["attributions"],
                "bias": result["bias"],
                "epistemic": result["epistemic"],
                "competing_explanations": result["competing_explanations"],
                "creator_symmetry": result["creator_symmetry"],
                "honesty": result["honesty"],
                "hosted_v1": "lamb-check-only",
                "ask_jeeves": True,
                "jeeves_sovereign": False,
                "human_check": True,
                "agent_no_send": True,
                "site_context_n": result.get("site_context_n", 0),
            },
        }


def models_payload() -> dict[str, Any]:
    return {
        "object": "list",
        "data": [
            {
                "id": m,
                "object": "model",
                "created": 0,
                "owned_by": "azai",
            }
            for m in MODELS
        ],
    }
