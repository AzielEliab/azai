"""AZAI (Aziel Artificial Intelligence) — J.E.E.V.E.S. ground-up local/mesh AI.

True local AI: a standalone ground-up local core with J.E.E.V.E.S.
(Ask Jeeves research assistant & ethics/assistant instrument). Not sovereign.
Lamb Lens first — Peace → Clarity → Service; public Corpus posture;
never the operator. OpenAI-compatible local API. Not a hosted paid-key proxy.

When a workload needs more RAM or compute hardware, J.E.E.V.E.S. partitions
and coordinates across AZNet, AZExchange, and AzielTether nodes directly or
through aziel-runtime FragGate (new_door=False, spend=False).

Optional paid GPT/Grok/Venice blend happens on the operator's local
`azai serve` only. The hosted Worker /v1 is lamb-check ONLY.

Author: Aziel Eliab, 2026. Apache-2.0.

Standalone from AZ-OS, GodLock, ForgeReceipts.

Forks are welcome and always allowed.
"""

from __future__ import annotations

from azai.config import APP_NAME, DEFAULT_MODEL, LIMITATION, MODELS, UI_PORT

__version__ = "0.3.1"
__author__ = "Aziel Eliab"
__all__ = [
    "APP_NAME",
    "DEFAULT_MODEL",
    "LIMITATION",
    "MODELS",
    "UI_PORT",
    "__version__",
]
