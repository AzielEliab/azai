"""Ground-up J.E.E.V.E.S. LLM architecture & AZNet/AZExchange/AzielTether/aziel-runtime mesh sharing.

Design goal:
- Completely replaces third-party local runner dependencies with a ground-up
  J.E.E.V.E.S. architecture.
- Runs locally with zero weights required for the investigative core
  (local_core_live=True).
- When a workload needs more RAM or compute hardware, partitions shard jobs
  across AZNet nodes (hash-verified local ledger), matched without currency
  via AZExchange (preview-match v0.1 schema), synced via AzielTether
  (prefer-central / peer-sync-when-down / reconcile-on-restore), and callable
  directly through AzielEliab/aziel-runtime FragGate (/v1/fraggate/*,
  new_door=False, spend=False).

Honesty invariant:
- Never claims multi-node hardware execution or trained ground-up weights are
  LIVE until real hardware/weights exist. Every status and plan response
  carries explicit honesty flags.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

from azai.config import (
    AZIEL_RUNTIME_FRAGGATE_CALL,
    AZIEL_RUNTIME_FRAGGATE_DESCRIBE,
    AZIEL_RUNTIME_FRAGGATE_LIST,
    AZIEL_RUNTIME_FRAGGATE_VERIFY,
    AZIEL_RUNTIME_TIMEOUT,
    AZIEL_RUNTIME_URL,
)
from azai.debug import dlog

# Schema pattern from AzielEliab/AZExchange schema/input.schema.json
_EXCHANGE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,95}$")
_EXCHANGE_KINDS = frozenset({"storage", "compute", "bandwidth", "research", "service"})

# Test hook for offline deterministic testing of aziel-runtime FragGate calls.
# Signature: fn(op: str, payload: dict) -> dict
FRAGGATE_TEST_HOOK: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None


def honesty_flags() -> dict[str, Any]:
    """Explicit honesty flags for J.E.E.V.E.S. local core & mesh node sharing."""
    return {
        "local_core_live": True,
        "protocol_wired": True,
        "fraggate_wired": True,
        "new_door": False,
        "multi_node_hardware_live": False,
        "ground_up_weights_trained": False,
        "spend": False,
        "bias_immune": False,
        "sovereign": False,
        "score_is_source": False,
        "published_rewritten": False,
        "dissent_trail_open": True,
        "hardware_pending_note": (
            "Local investigative core and AZNet/AZExchange/AzielTether/aziel-runtime "
            "FragGate contracts are implemented and verified; live multi-node RAM/compute "
            "execution requires operator-supplied AZNet hardware nodes and trained weights."
        ),
    }


def _sha256_json(data: Any) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class MeshNode:
    """An AZNet node descriptor with local hash-ledger verification."""

    node_id: str
    ram_mb: int
    compute_units: int
    aznet_pair_hash: str
    tether_mode: str = "prefer-central"
    peer_url: str = ""
    available: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "ram_mb": self.ram_mb,
            "compute_units": self.compute_units,
            "aznet_pair_hash": self.aznet_pair_hash,
            "tether_mode": self.tether_mode,
            "peer_url": self.peer_url,
            "available": self.available,
        }


def default_local_node(local_ram_mb: int = 2048, compute_units: int = 4) -> MeshNode:
    """Represent the local machine as an AZNet node (loopback, zero spend)."""
    seed = "aznet-local-" + str(local_ram_mb) + "-" + str(compute_units)
    pair_hash = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return MeshNode(
        node_id="aznet.local.0",
        ram_mb=max(256, int(local_ram_mb)),
        compute_units=max(1, int(compute_units)),
        aznet_pair_hash=pair_hash,
        tether_mode="prefer-central",
        peer_url="http://127.0.0.1:8874",
        available=True,
    )


def build_azexchange_preview_match(
    *,
    offer_id: str,
    request_id: str,
    provider: str,
    consumer: str,
    offered_units: int,
    requested_units: int,
    offered_kind: str = "compute",
    requested_kind: str = "compute",
    offer_valid_until: int | None = None,
    now: int | None = None,
) -> dict[str, Any]:
    """Build and validate a strict AzielEliab/AZExchange preview-match v0.1 payload.

    Matches AzielEliab/AZExchange schema/input.schema.json (no currency, no settlement,
    advisory only).
    """
    ts_now = int(time.time()) if now is None else int(now)
    valid_until = ts_now + 600 if offer_valid_until is None else int(offer_valid_until)
    payload = {
        "offerId": offer_id,
        "requestId": request_id,
        "requestedOfferId": offer_id,
        "provider": provider,
        "consumer": consumer,
        "offeredKind": offered_kind,
        "requestedKind": requested_kind,
        "offeredUnits": int(offered_units),
        "requestedUnits": int(requested_units),
        "offerValidUntil": valid_until,
        "now": ts_now,
    }
    errors: list[str] = []
    for key in ("offerId", "requestId", "requestedOfferId", "provider", "consumer"):
        val = str(payload[key])
        if not _EXCHANGE_ID_RE.match(val):
            errors.append("invalid_id:" + key)
    if offered_kind not in _EXCHANGE_KINDS or requested_kind not in _EXCHANGE_KINDS:
        errors.append("invalid_kind")
    if payload["offeredUnits"] < 0 or payload["requestedUnits"] < 0:
        errors.append("negative_units")
    if payload["offerValidUntil"] < payload["now"]:
        errors.append("offer_expired")
    if offered_kind != requested_kind:
        errors.append("kind_mismatch")
    if payload["offeredUnits"] < payload["requestedUnits"]:
        errors.append("insufficient_units")
    if provider == consumer:
        errors.append("self_exchange_disallowed")

    matched = len(errors) == 0
    return {
        "schema": "AZExchange/preview-match/v0.1",
        "advisory_only": True,
        "currency": None,
        "settlement": False,
        "matched": matched,
        "errors": errors,
        "payload": payload,
        "digest": _sha256_json(payload),
    }


def build_tether_envelope(
    *,
    job_id: str,
    shard_index: int,
    shard_count: int,
    node_id: str,
    payload_hash: str,
    prev_hash: str = "0" * 64,
    central_up: bool = False,
) -> dict[str, Any]:
    """Build an AzielTether hash-chained sync envelope.

    Follows AzielEliab/azieltether protocol:
    1. Prefer central (/v1/health + /v1/ingest) when reachable.
    2. Peer-sync-when-down (peer URLs) when central is down or offline.
    3. Reconcile on restore via hash-chained item digests.
    """
    mode = "prefer-central" if central_up else "peer-sync-when-down"
    item = {
        "job_id": job_id,
        "shard_index": shard_index,
        "shard_count": shard_count,
        "node_id": node_id,
        "payload_hash": payload_hash,
        "prev_hash": prev_hash,
        "tether_mode": mode,
        "reconcile_on_restore": True,
    }
    return {
        "protocol": "AzielTether/v1",
        "mode": mode,
        "item": item,
        "chain_hash": _sha256_json(item),
    }


def plan_compute_partition(
    *,
    prompt_hash: str,
    required_ram_mb: int = 2048,
    required_compute_units: int = 4,
    local_node: MeshNode | None = None,
    peer_nodes: list[MeshNode] | None = None,
    now: int | None = None,
) -> dict[str, Any]:
    """Plan local vs AZNet/AZExchange/AzielTether RAM & compute sharding.

    - If local_node satisfies required_ram_mb and required_compute_units,
      execution stays 100% local.
    - If more RAM or compute hardware is needed, partitions shards across
      available peer AZNet nodes, generates strict AZExchange preview-match
      records, and wraps each shard in an AzielTether hash-chained envelope.
    """
    local = local_node or default_local_node()
    peers = [n for n in (peer_nodes or []) if n.available and n.node_id != local.node_id]
    ts_now = int(time.time()) if now is None else int(now)
    job_id = "jeeves-" + prompt_hash[:12]

    needs_mesh = (
        required_ram_mb > local.ram_mb
        or required_compute_units > local.compute_units
    )

    shards: list[dict[str, Any]] = []
    exchange_matches: list[dict[str, Any]] = []
    tether_envelopes: list[dict[str, Any]] = []

    if not needs_mesh:
        shards.append(
            {
                "shard_index": 0,
                "node_id": local.node_id,
                "ram_mb": min(required_ram_mb, local.ram_mb),
                "compute_units": min(required_compute_units, local.compute_units),
                "aznet_pair_hash": local.aznet_pair_hash,
                "execution": "local",
            }
        )
        tether_envelopes.append(
            build_tether_envelope(
                job_id=job_id,
                shard_index=0,
                shard_count=1,
                node_id=local.node_id,
                payload_hash=prompt_hash,
            )
        )
        satisfied = True
        shortfall_ram_mb = 0
        shortfall_compute = 0
    else:
        rem_ram = max(0, required_ram_mb - local.ram_mb)
        rem_compute = max(0, required_compute_units - local.compute_units)
        shards.append(
            {
                "shard_index": 0,
                "node_id": local.node_id,
                "ram_mb": min(required_ram_mb, local.ram_mb),
                "compute_units": min(required_compute_units, local.compute_units),
                "aznet_pair_hash": local.aznet_pair_hash,
                "execution": "local",
            }
        )
        prev_hash = "0" * 64
        for idx, peer in enumerate(peers, start=1):
            if rem_ram <= 0 and rem_compute <= 0:
                break
            alloc_ram = min(rem_ram, peer.ram_mb)
            alloc_compute = min(rem_compute, peer.compute_units)
            if alloc_ram <= 0 and alloc_compute <= 0:
                continue
            requested_units = max(1, alloc_compute if alloc_compute > 0 else max(1, alloc_ram // 512))
            offered_units = max(peer.compute_units, requested_units)
            match = build_azexchange_preview_match(
                offer_id=f"offer.{peer.node_id}.{idx}",
                request_id=f"req.{job_id}.{idx}",
                provider=peer.node_id,
                consumer=local.node_id,
                offered_units=offered_units,
                requested_units=requested_units,
                offered_kind="compute",
                requested_kind="compute",
                offer_valid_until=ts_now + 600,
                now=ts_now,
            )
            exchange_matches.append(match)
            if match["matched"]:
                shards.append(
                    {
                        "shard_index": idx,
                        "node_id": peer.node_id,
                        "ram_mb": alloc_ram,
                        "compute_units": alloc_compute,
                        "aznet_pair_hash": peer.aznet_pair_hash,
                        "exchange_digest": match["digest"],
                        "execution": "mesh-planned",
                    }
                )
                rem_ram = max(0, rem_ram - alloc_ram)
                rem_compute = max(0, rem_compute - alloc_compute)

        total_shards = len(shards)
        for s in shards:
            env = build_tether_envelope(
                job_id=job_id,
                shard_index=s["shard_index"],
                shard_count=total_shards,
                node_id=s["node_id"],
                payload_hash=prompt_hash,
                prev_hash=prev_hash,
            )
            prev_hash = env["chain_hash"]
            tether_envelopes.append(env)

        shortfall_ram_mb = rem_ram
        shortfall_compute = rem_compute
        satisfied = shortfall_ram_mb == 0 and shortfall_compute == 0

    plan = {
        "job_id": job_id,
        "architecture": "J.E.E.V.E.S. Ground-Up Local + AZNet Mesh Core",
        "needs_mesh": needs_mesh,
        "satisfied": satisfied,
        "required_ram_mb": required_ram_mb,
        "required_compute_units": required_compute_units,
        "shortfall_ram_mb": shortfall_ram_mb,
        "shortfall_compute_units": shortfall_compute,
        "shards": shards,
        "azexchange_matches": exchange_matches,
        "azieltether_envelopes": tether_envelopes,
        "fraggate_route": {
            "runtime_url": os.environ.get("AZAI_RUNTIME_URL") or AZIEL_RUNTIME_URL,
            "single_door": "/v1/fraggate/call",
            "new_door": False,
            "slugs": ["azexchange", "azieltether", "aznet"],
        },
        "honesty": honesty_flags(),
    }
    plan["plan_hash"] = _sha256_json(plan)
    return plan


def runtime_url_error(url: str) -> str | None:
    """Allow https:// anywhere, or http:// only on loopback. Never file:// or others."""
    from urllib.parse import urlparse

    try:
        parsed = urlparse(url or "")
    except ValueError:
        return "AZAI_RUNTIME_URL is not a valid URL"
    scheme = (parsed.scheme or "").lower()
    host = (parsed.hostname or "").lower()
    if scheme == "https" and host:
        return None
    if scheme == "http" and host in {"127.0.0.1", "localhost", "::1"}:
        return None
    return "AZAI_RUNTIME_URL must use https:// (or http://127.0.0.1 / http://localhost for local dev)"


class AzielRuntimeBridge:
    """Direct FragGate client for AzielEliab/aziel-runtime (new_door=False, spend=False).

    Routes AZExchange, AzielTether, and AZNet node-sharing operations through
    the existing aziel-runtime FragGate door (/v1/fraggate/list, /describe,
    /call, /verify). Never creates a second execution door.
    """

    def __init__(self, base_url: str | None = None, timeout: float = AZIEL_RUNTIME_TIMEOUT) -> None:
        self.base_url = (base_url or os.environ.get("AZAI_RUNTIME_URL") or AZIEL_RUNTIME_URL).rstrip("/")
        self.timeout = timeout
        self.url_error = runtime_url_error(self.base_url)

    def endpoint(self, path: str) -> str:
        return self.base_url + path

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        if self.url_error:
            return {"ok": False, "error": self.url_error, "new_door": False, "spend": False}
        if FRAGGATE_TEST_HOOK is not None:
            hooked = FRAGGATE_TEST_HOOK(path, body or {})
            if not isinstance(hooked, dict):
                return {
                    "ok": False,
                    "error": "aziel-runtime returned a non-object JSON response",
                    "new_door": False,
                    "spend": False,
                }
            return hooked
        url = self.base_url + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Accept": "application/json", "User-Agent": "AZAI-JEEVES/0.4.0"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        dlog("fraggate", method=method, path=path)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if not raw.strip():
                    return {"ok": True}
                parsed = json.loads(raw)
                if not isinstance(parsed, dict):
                    return {
                        "ok": False,
                        "error": "aziel-runtime returned a non-object JSON response",
                        "new_door": False,
                        "spend": False,
                    }
                return parsed
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
            return {
                "ok": False,
                "error": f"aziel-runtime unreachable: {exc}",
                "new_door": False,
                "spend": False,
            }

    def list_softwares(self) -> dict[str, Any]:
        res = self._request("GET", "/v1/fraggate/list")
        return {
            "ok": bool(res.get("ok", True)) and "error" not in res,
            "endpoint": self.endpoint("/v1/fraggate/list"),
            "new_door": False,
            "spend": False,
            "response": res,
        }

    def describe_slug(self, slug: str) -> dict[str, Any]:
        res = self._request("POST", "/v1/fraggate/describe", {"slug": slug})
        return {
            "ok": bool(res.get("ok", True)) and "error" not in res,
            "slug": slug,
            "endpoint": self.endpoint("/v1/fraggate/describe"),
            "new_door": False,
            "spend": False,
            "response": res,
        }

    def call_op(
        self,
        slug: str,
        op: str,
        payload: dict[str, Any] | None = None,
        *,
        dry_run: bool = True,
        confirm: bool = False,
    ) -> dict[str, Any]:
        """Call an existing FragGate operation on aziel-runtime.

        Defaults to dry_run=True and confirm=False so no unintended side effects
        occur without explicit human confirmation.
        """
        allowed_slugs = {"azexchange", "azieltether", "aznet", "mesh"}
        if slug not in allowed_slugs:
            return {
                "ok": False,
                "error": f"unsupported mesh slug: {slug}",
                "new_door": False,
                "spend": False,
            }
        envelope = {
            "slug": slug,
            "op": op,
            "payload": payload or {},
            "dry_run": bool(dry_run),
            "confirm": bool(confirm) and not bool(dry_run),
        }
        res = self._request("POST", "/v1/fraggate/call", envelope)
        return {
            "ok": bool(res.get("ok", True)) and "error" not in res,
            "slug": slug,
            "op": op,
            "dry_run": envelope["dry_run"],
            "confirm": envelope["confirm"],
            "new_door": False,
            "spend": False,
            "endpoint": self.endpoint("/v1/fraggate/call"),
            "request_hash": _sha256_json(envelope),
            "response": res,
        }

    def verify_receipt(self, receipt_hash: str) -> dict[str, Any]:
        res = self._request("POST", "/v1/fraggate/verify", {"hash": receipt_hash})
        return {
            "ok": bool(res.get("ok", True)) and "error" not in res,
            "endpoint": self.endpoint("/v1/fraggate/verify"),
            "new_door": False,
            "spend": False,
            "response": res,
        }

    def dispatch_mesh_plan(
        self,
        plan: dict[str, Any],
        *,
        dry_run: bool = True,
        confirm: bool = False,
    ) -> dict[str, Any]:
        """Execute a mesh partition plan's AZExchange/AzielTether/AZNet steps via FragGate."""
        steps: list[dict[str, Any]] = []
        for match in plan.get("azexchange_matches") or []:
            steps.append(
                self.call_op(
                    "azexchange",
                    "preview-match",
                    match.get("payload") or {},
                    dry_run=dry_run,
                    confirm=confirm,
                )
            )
        for env in plan.get("azieltether_envelopes") or []:
            steps.append(
                self.call_op(
                    "azieltether",
                    "peer-sync" if env.get("mode") == "peer-sync-when-down" else "ingest",
                    env.get("item") or {},
                    dry_run=dry_run,
                    confirm=confirm,
                )
            )
        for shard in plan.get("shards") or []:
            steps.append(
                self.call_op(
                    "aznet",
                    "verify_hash",
                    {
                        "node_id": shard.get("node_id"),
                        "aznet_pair_hash": shard.get("aznet_pair_hash"),
                    },
                    dry_run=dry_run,
                    confirm=confirm,
                )
            )
        return {
            "ok": all(s.get("ok") for s in steps) if steps else True,
            "plan_hash": plan.get("plan_hash"),
            "dry_run": dry_run,
            "new_door": False,
            "spend": False,
            "steps": steps,
            "honesty": honesty_flags(),
        }


def clear_fraggate_hook() -> None:
    global FRAGGATE_TEST_HOOK
    FRAGGATE_TEST_HOOK = None
