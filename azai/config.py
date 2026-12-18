"""AZAI constants. Honest scope lives here so the UI, CLI, and Worker agree."""

from __future__ import annotations

APP_NAME = "AZAI"
INSTRUMENT = "J.E.E.V.E.S."
UI_HOST = "127.0.0.1"
UI_PORT = 8860
DATA_DIR_NAME = "AZAI_DATA"
CONSTITUTION_VERSION = "2.0"

# Default core is local: ground-up J.E.E.V.E.S. investigative core.
# Mesh mode coordinates compute/RAM sharding across AZNet, AZExchange,
# AzielTether, and aziel-runtime FragGate (new_door=False, spend=False).
# Optional paid blend (gpt/grok/venice) stays on the operator's machine only.
MODELS = ("local", "mesh", "blend", "gpt", "grok", "venice")
DEFAULT_MODEL = "local"

AZIEL_RUNTIME_URL = "https://aziel-runtime.vibelock.workers.dev"
AZIEL_RUNTIME_FRAGGATE_LIST = AZIEL_RUNTIME_URL + "/v1/fraggate/list"
AZIEL_RUNTIME_FRAGGATE_DESCRIBE = AZIEL_RUNTIME_URL + "/v1/fraggate/describe"
AZIEL_RUNTIME_FRAGGATE_CALL = AZIEL_RUNTIME_URL + "/v1/fraggate/call"
AZIEL_RUNTIME_FRAGGATE_VERIFY = AZIEL_RUNTIME_URL + "/v1/fraggate/verify"
AZIEL_RUNTIME_TIMEOUT = 15.0

GPT_URL = "https://api.openai.com/v1/chat/completions"
GPT_MODEL = "gpt-4o-mini"
GROK_URL = "https://api.x.ai/v1/chat/completions"
GROK_MODEL = "grok-3-mini"
GROK_MODEL_ALT = "grok-2-latest"
VENICE_URL = "https://api.venice.ai/api/v1/chat/completions"
VENICE_URL_ALT = "https://api.venice.ai/v1/chat/completions"
VENICE_MODEL = "llama-3.3-70b"

PROVIDER_TIMEOUT = 30.0

# Hardening: refuse oversized POSTs (local UI and hosted lamb-check).
MAX_BODY_BYTES = 1_048_576  # 1 MiB

SAMPLE_PROMPT = "Explain receipts in one sentence, please."

VIEWS = ("simple", "advanced")

# Phrases that must never appear in the loopback UI or Worker (no telemetry).
TELEMETRY_FORBIDDEN = (
    "google-analytics",
    "googletagmanager",
    "gtag(",
    "mixpanel",
    "segment.io",
    "sentry.io",
    "amplitude.com",
    "hotjar",
    "fullstory",
)

# Hosted Worker must never contain these as live secrets or provider calls.
WORKER_KEY_MARKERS = (
    "sk-",
    "xai-",
    "Bearer ",
)
WORKER_PROVIDER_HOSTS = (
    "api.openai.com",
    "api.x.ai",
    "api.venice.ai",
)

LIMITATION = (
    "AZAI is true local AI: a standalone ground-up local core with J.E.E.V.E.S. "
    "(Ask Jeeves research assistant and ethics/assistant instrument). "
    "THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT. "
    "Not sovereign. Not the final authority. "
    "Lamb Lens first — Peace → Clarity → Service; public Corpus posture; never the operator. "
    "J.E.E.V.E.S. cannot modify scores; same rights as a normal user; challenges its creator "
    "as readily as anyone. "
    "Hub is a blank key: it does not interpret meaning. "
    "Default model=local runs the ground-up investigative core with epistemic tagging, "
    "bias surfacing (bias_immune=false), competing explanations, and hash-chained lattice receipts. "
    "model=mesh partitions RAM/compute across AZNet, AZExchange, and AzielTether nodes "
    "directly or via aziel-runtime FragGate (new_door=false, multi_node_hardware_live=false, spend=false). "
    "Optional paid blend (gpt / grok / venice) is labeled in both Simple and Advanced views. "
    "AZAI is not a kernel, not a worm, not IP-blocking malware, not a VPN, "
    "and not a hosted paid-key proxy. Hosted /v1 is lamb-check ONLY. "
    "Site assistants (www.azielcorpuslibrary.net) call local azai serve with optional site_context. "
    "Constitutional gate, not a proof of ethics."
)

MOTTO = "Truth belongs to the Source; understanding belongs to service."

LAN_RISK = (
    "Binding a non-loopback --host exposes the OpenAI-compatible API on that "
    "interface with no auth beyond a dummy key. Anyone who can reach the port "
    "can use the local J.E.E.V.E.S. core, mesh planner, and any paid keys set "
    "on this machine. Prefer 127.0.0.1. On-site LAN is for a trusted network only."
)
