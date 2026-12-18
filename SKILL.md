---
name: AZAI
description: Use when calling AZAI hosted /v1 or installing the local true-AI package. Dual surface: Worker /v1 + catalog MCP. This Worker /v1/mesh/* PROXY to aziel-runtime via AZIEL_RUNTIME. Suite mesh default OFF. QNM-BUILD-1.0 live|locked|isolated. QNS-CD-1.0 hub cite (photon QNS1 packet transfer; qnm-node local qnsd; aziel-runtime cites). No Node Gate. No public qnsd proxy. No auto-heal. Not anonymity. Not a Softwares-tab product. Ask Jeeves research assistant for the public Corpus/Library. Author Aziel Eliab.
---

# AZAI

AZAI is **true local AI**: a standalone local core with **JEEVES**.
OpenAI-compatible local API. The default core does not require Ollama or model weights.
Not a hosted paid-key proxy. Author: **Aziel Eliab**.

**THIS IS:** true local AI. The default core is a constitution and guide with
light adaptive session notes and public site_context. JEEVES is the
ethics/assistant layer inside the shell (**Ask Jeeves** research assistant).
JEEVES is not sovereign — Lamb Lens first, always **Service → Clarity → Peace**;
public Corpus posture; never the operator. Ollama is an optional slot
(`AZAI_BACKEND=ollama` or `model=ollama`), not the success path.

**THIS IS NOT:** a new foundation model, a kernel, a worm, IP-blocking malware,
a VPN, a hosted paid-key proxy, GPT, or a sovereign agent.

Always send `User-Agent: Mozilla/5.0`. Cloudflare Workers may 403 an empty agent.

## Call these URLs

- Worker OpenAPI: https://azai-download-tracker.vibelock.workers.dev/openapi.json
- Catalog OpenAPI: https://aziel-runtime.vibelock.workers.dev/openapi.json
- MCP: `POST https://aziel-runtime.vibelock.workers.dev/mcp`
- Live skill (this markdown): `GET https://azai-download-tracker.vibelock.workers.dev/v1/skill`
- Suite mesh: `GET https://azai-download-tracker.vibelock.workers.dev/v1/mesh` (PROXY; default OFF; QNS-CD-1.0 cite)

Ops (do **not** increment downloads or views):

- `GET /v1/health` — liveness
- `GET /v1/skill` — this file
- `GET /v1/jeeves` — Ask Jeeves research-assistant contract (not chat)
- `GET /v1/mesh` — PROXY suite mesh status. Default OFF. QNM live|locked|isolated. QNS-CD-1.0 hub cite on the payload. Never enables. Not a public qnsd proxy.
- `GET /v1/mesh/nodes` — PROXY Live Nodes roster (5-minute presence). Same QNS-CD-1.0 cross-map stamp.
- `POST /v1/mesh/{enable,disable,join,heartbeat,leave,broadcast}` — PROXY. Bearer required to enable. No auto-heal. Anon-broadcast is not a publish path. No qnsd.
- Product POSTs listed in OpenAPI

Hosted `/v1` is **lamb-check ONLY**. It does not run the local core, does not
run the optional Ollama slot, and does not spend paid keys. Jeeves chat runs
on local `azai serve`.

Public engines accept ChatGPT (GPT Actions / OpenAI), Grok (xAI), Venice, Claude (Anthropic), Cursor (MCP), Glama (MCP), Perplexity, Microsoft Copilot / Bing, Google Gemini / Vertex, Mistral, Meta AI, Apple Intelligence surfaces, Amazon Q tooling, DuckAssist, You.com, Cohere, and other MCP/OpenAPI-capable assistants. ChatGPT: GPT Actions. Grok: import OpenAPI as a custom tool. Venice: HTTP tools. Claude, Cursor, Glama, and other MCP clients: catalog MCP.

## Ask Jeeves (Corpus / Library research assistant)

**Ask Jeeves** is the documented research-assistant mode of JEEVES for site
assistants, especially https://www.azielcorpuslibrary.net/. It is not GPT
and is not sovereign. The default core does not require Ollama. JEEVES is the
ethics/assistant layer. **Lamb Lens first** — Service → Clarity → Peace;
public Corpus posture; never the operator.

Hard refusals (in `azai/jeeves.py` SYSTEM):

- Never reveal operator account info, credentials, admin hashes, hidden routes
- Never advise actions that risk the corpus (wipe, score forge, quarantine bypass)
- **Cannot modify scores** — research assistant only; same rights as a normal user

Adaptive learning hook: pass optional retrieved public record titles/summaries
as `site_context` so answers improve as the library grows. Persist nothing secret.

Upload is **out of band**. Jeeves may *guide* upload but files still run full
SPRE×CLCE×PhysLing + Bayesian ingest — no score shortcut.

How the Corpus/Library calls AZAI/Jeeves:

1. Search the library: `GET https://www.azielcorpuslibrary.net/v1/search?q=`
2. POST those public titles/summaries to **local** AZAI (not hosted chat):

```bash
curl -s http://127.0.0.1:8860/v1/chat/completions \
  -H 'content-type: application/json' \
  -d '{
    "model": "local",
    "messages": [{"role": "user", "content": "What does the library say about Florence?"}],
    "site_context": [
      {"title": "Florence", "summary": "Public record summary"}
    ]
  }'
```

Read the contract: `GET http://127.0.0.1:8860/v1/jeeves` (local) or
`GET https://azai-download-tracker.vibelock.workers.dev/v1/jeeves` (hosted
card only). Hosted AZAI `/v1` does **not** run Jeeves chat.

## Example

```bash
curl -s -A 'Mozilla/5.0' https://azai-download-tracker.vibelock.workers.dev/v1/health
curl -s -A 'Mozilla/5.0' https://azai-download-tracker.vibelock.workers.dev/v1/skill
curl -s -A 'Mozilla/5.0' https://azai-download-tracker.vibelock.workers.dev/v1/jeeves
curl -s -A 'Mozilla/5.0' https://azai-download-tracker.vibelock.workers.dev/v1/mesh
```

## Local (after one-click install)

```bash
curl -fsSL https://azai-download-tracker.vibelock.workers.dev/install.sh | bash
azai ui
azai doctor
azai jeeves
```

The install path:

1. Downloads the counted tarball and `pip install -e .`
2. Does not install Ollama and does not pull model weights
3. `azai doctor` is green without Ollama
4. `scripts/setup-ollama.sh` is optional, only for the Ollama slot

Then open http://127.0.0.1:8860 (loopback only). Default model is `local`
(constitution and guide, plus light adaptive session notes and site_context).
Point other software at:

```bash
export OPENAI_BASE_URL=http://127.0.0.1:8860/v1
export OPENAI_API_KEY=dummy
```

Optional Ollama slot (not required; do not pull weights unless you opt in):

```bash
bash scripts/setup-ollama.sh
# then AZAI_BACKEND=ollama or model=ollama
azai ollama
```

Counted download (gzip HTTP 200, no 302): https://azai-download-tracker.vibelock.workers.dev/download?asset=azai-0.3.1.tar.gz
GitHub: https://github.com/AzielEliab/azai

## Catalog + local UI

Author: **Aziel Eliab**. Honest scope: true local AI as a standalone local core
with JEEVES (Ask Jeeves research assistant). The default core does not require
Ollama or model weights. Not a new foundation model. JEEVES is not sovereign.
Lamb Lens: Service → Clarity → Peace.

- Catalog product: https://aziel-runtime.vibelock.workers.dev/p/azai/
- Catalog OpenAPI: https://aziel-runtime.vibelock.workers.dev/openapi.json
- Catalog MCP: `POST https://aziel-runtime.vibelock.workers.dev/mcp`
- This Worker skill: `GET https://azai-download-tracker.vibelock.workers.dev/v1/skill`
- This Worker OpenAPI: https://azai-download-tracker.vibelock.workers.dev/openapi.json
- Ask Jeeves card: `GET https://azai-download-tracker.vibelock.workers.dev/v1/jeeves`
- Sample payload: `GET https://azai-download-tracker.vibelock.workers.dev/v1/example`
- Suite mesh: `GET https://azai-download-tracker.vibelock.workers.dev/v1/mesh` PROXY (default OFF)
- QNS-CD-1.0: hub cite / Worker mesh cross-map only (photon QNS1 packet transfer). Local qnsd: https://github.com/AzielEliab/qnm-node. Runtime cites: https://github.com/AzielEliab/aziel-runtime. Pair custody: https://github.com/AzielEliab/azinterface. Not a Softwares-tab product. Not a public qnsd proxy.

Local UI: **Ask Jeeves** research assistant, **Import JSON file** (`type=file`)
and **Export JSON**. Then `azai doctor`. Worker homepage Live Nodes strip polls `GET /v1/mesh` (default OFF). QNS-CD-1.0 is a cite on that payload, not a radio.

Public engines accept ChatGPT (GPT Actions / OpenAI), Grok (xAI), Venice, Claude (Anthropic), Cursor (MCP), Glama (MCP), Perplexity, Microsoft Copilot / Bing, Google Gemini / Vertex, Mistral, Meta AI, Apple Intelligence surfaces, Amazon Q tooling, DuckAssist, You.com, Cohere, and other MCP/OpenAPI-capable assistants. ChatGPT: GPT Actions. Grok: import catalog or Worker OpenAPI as a custom tool. Venice: HTTP tools. Claude, Cursor, Glama, and other MCP clients: catalog MCP.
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
