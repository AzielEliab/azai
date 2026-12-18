# AZAI download tracker (Cloudflare Worker)

Counts GitHub-release downloads for AZAI across the canonical
repository, other branches, and forks. Forks are identified by GitHub
`owner/repo`.

Homepage is an **isolated counter**: the number is on the download
button. Nobody reports a download. The click is the count.

GET `/download` **serves** the tarball via `env.ASSETS.fetch`. It does
not 302 to GitHub. `Cache-Control: private, no-store`.

`totalKey()` = `azai|__total__`. PROJECT `azai`. Worker
`azai-download-tracker`. KV namespace `AZAI_DOWNLOADS` bound as
`DOWNLOADS`.

No secrets belong in this directory.

True local AI: a standalone local core with JEEVES. Ollama is optional. Not a new foundation model.
JEEVES is not sovereign. Hosted `/v1` is lamb-check ONLY (plus health/models).
Never a paid-key proxy. Forks are welcome and always allowed.

This worker is AZAI only. It is not mixed with AZ-OS, GodLock,
ForgeReceipts, The ARK, or any other product.

Isolated counter: Worker `azai-download-tracker`, project `azai`.

## Bindings

| Binding     | Type | Purpose |
|-------------|------|---------|
| `DOWNLOADS` | KV   | Counters keyed `project|owner|repo|branch|fork` |
| `AZIEL_RUNTIME` | service | Suite mesh PROXY to aziel-runtime (`/v1/mesh/*`) |

KV id in `wrangler.toml`: `155f641feb8244bea7fa245133128a32`. Binding name MUST stay `DOWNLOADS` (not
`AZAI_DOWNLOADS` — that is the Cloudflare namespace title).

## Routes

| Method | Path | Behavior |
|--------|------|----------|
| GET | `/` | Isolated homepage: live count on the download button |
| GET | `/download?repo=&tag=&asset=` | Increment KV, serve the asset from `ASSETS` |
| GET | `/count` | JSON `{project, views, downloads, total}` |
| GET | `/stats` | JSON totals plus per-repo and per-branch breakdown |
| POST | `/event` | A fork reports a download |

Tracked asset URL:

```
https://azai-download-tracker.vibelock.workers.dev/download?asset=azai-0.3.1.tar.gz
```

Rebuild the counted tarball from the repo root:

```
bash scripts/pack-tarball.sh
```

## CORS

All responses include `Access-Control-Allow-Origin: *`.

## AI runtime (`/v1`)

CORS `*`. `GET /v1/health`, `GET /v1/models`, `GET /v1/skill`, `GET /v1/jeeves`
(Ask Jeeves contract; not chat), `POST /v1/lamb-check` `{text}`,
`GET /openapi.json` (OpenAPI 3.1), `GET /ai`.
Routes under `/v1` **do not** increment download KV.
Lamb check is the JS port of `azai/lamb.py`. No provider proxy.

Help page: `/ai`. Combined catalog: https://aziel-runtime.vibelock.workers.dev/

POST `/v1/lamb-check` rejects bodies larger than 1 MiB (413). No API keys live in this Worker.

`/v1/mesh/*` PROXY to aziel-runtime suite mesh (`AZIEL_RUNTIME` / `https://aziel-runtime.vibelock.workers.dev`). Default OFF. QNM-BUILD-1.0 live|locked|isolated. QNS-CD-1.0 hub cite / Worker mesh cross-map (photon QNS1 packet transfer; local qnsd in [qnm-node](https://github.com/AzielEliab/qnm-node); runtime cites in [aziel-runtime](https://github.com/AzielEliab/aziel-runtime)). No Node Gate. No public qnsd proxy. No auto-heal. Not anonymity. Not a Softwares-tab product. Human UI Live Nodes strip polls `GET /v1/mesh`.

Verify: `curl -sS -A 'Mozilla/5.0' https://azai-download-tracker.vibelock.workers.dev/v1/mesh/status` returns MESH-OK style JSON with `enabled: false` by default and a `qns_cd` / `qns_cd_spec` cross-map (`QNS-CD-1.0`).

## Human / bot schema (`/stats` and `/count`)

Additive dual-count (Whitestone canary). Classification lives in `src/classify.js`
and response shaping in `src/stats-shape.js`.

Invariant: `views === views_human + views_bot` and
`downloads === downloads_human + downloads_bot`.

Legacy strategy (b): existing KV totals are never reset. Pre-split remainder
is shown as bot on read (`views_bot = views - views_human`). Author: Aziel Eliab only.
---

## Addendum (2026-12-18) — J.E.E.V.E.S. Ground-Up Local/Mesh Architecture, Peace → Clarity → Service, and 7-Principle Closures

*Published lines above are preserved verbatim per NO-REWRITE. This dated addendum supersedes earlier Ollama optional-slot and Lamb Lens ordering notes.*

1. **Ollama Removed from Code, Defaults, Tests, and Worker:** AZAI now runs a standalone ground-up **J.E.E.V.E.S.** investigative & ethics core locally (`model=local`) with zero third-party runner dependency.
2. **Ground-Up Mesh Compute Sharing (`model=mesh`):** When a workload needs more RAM or compute hardware, J.E.E.V.E.S. partitions shards across **AzielEliab/aznet** nodes (device-local hash ledger), matches compute without currency via **AzielEliab/AZExchange** (`preview-match` v0.1 schema), syncs via **AzielEliab/azieltether** (prefer-central / peer-sync-when-down / reconcile-on-restore), and routes operations through **AzielEliab/aziel-runtime** FragGate (`/v1/fraggate/*`, `new_door: false`, `spend: false`). Honesty flags remain explicit everywhere: `local_core_live: true`, `protocol_wired: true`, `fraggate_wired: true`, `new_door: false`, `multi_node_hardware_live: false`, `ground_up_weights_trained: false`, `spend: false`.
3. **Canonical Lamb Lens Order (2026-12-18):** **Peace → Clarity → Service** (superseding `Service → Clarity → Peace`), enforced in lockstep across `azai/lamb.py` and `workers/download-tracker/src/engine.js`.
4. **Canonical J.E.E.V.E.S. Charter (verbatim):**
   - **J — Joy in Order:** Organize complexity without flattening it.
   - **E — Ethics First:** Capability never outranks restraint.
   - **E — Empirical Clarity:** Distinguish observation, inference, hypothesis, interpretation and verification.
   - **V — Voice as Service:** Speak to clarify, not dominate.
   - **E — Equilibrium:** Hold competing explanations without forcing premature closure.
   - **S — Stewardship:** Preserve the work, evidence, continuity and truth beyond ego or identity.
   - **Canonical relationship:** `THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT.` Not sovereign. Not the final authority. An assistant to humanity's capacity for independent judgment.
5. **7-Principle Audit Closures:**
   - *(1) Investigative capacity without replacing human agency:* structured investigative pipeline with `human_check: true` and `AGENT-NO-SEND: true`.
   - *(2) Expose bias without claiming immunity:* explicit `bias_immune: false`, framing/source bias signals, and 5-category epistemic tagging (`observation`, `inference`, `hypothesis`, `interpretation`, `verification`).
   - *(3) Assist ethical reasoning without claiming moral sovereignty:* `SOVEREIGN = False`, structured examinable ethical reasoning, and hash-chained appeal/override records (`/v1/appeal`).
   - *(4) Preserve evidence without dictating interpretation:* `prompt_hash`, `reply_hash`, and `source_hashes` in every lattice receipt (`score_is_source: false`, `published_rewritten: false`).
   - *(5) Challenge its creator as readily as anyone:* explicit creator-challenge symmetry (`creator_exempt: false`, `deference_granted: false`) for Aziel Eliab and all operators.
   - *(6) Make conclusions examinable, not compulsory:* Simple view preserves per-source/model attribution (never hidden) and surfaces competing explanations (Equilibrium).
   - *(7) Open evidence trail for dissenting humans:* rejected prompts stay out of plaintext transcripts while their SHA-256 `prompt_hash`, examinable reasoning, and dissenting human reviews (`/v1/evidence`, `/v1/dissent`) are hash-chained through the durable lattice ledger.
