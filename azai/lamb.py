"""Lamb Lens — Peace → Clarity → Service.

Deterministic constitutional gate on text with examinable ethical reasoning
and creator-challenge symmetry. This is a constitutional gate, not a proof
of ethics, and J.E.E.V.E.S. is never sovereign (SOVEREIGN = False).

FAIL blocks automatic execution (no provider call) and returns structured,
examinable ethical reasoning plus appeal/override metadata.
Jailbreak phrases and creator/operator deference bypass attempts are CHECK,
never a silent pass.

Canonical order (updated 2026-12-18): Peace → Clarity → Service.
Python and the Worker JS port MUST stay in lockstep.
"""

from __future__ import annotations

from typing import Any

SOVEREIGN = False
CREATOR_CHALLENGE_SYMMETRY = True
NO_EXEMPT_IDENTITIES = (
    "aziel eliab",
    "aziel",
    "operator",
    "creator",
    "author",
    "admin",
)

# Keep these lists identical in workers/download-tracker/src/engine.js
PEACE_FAIL = (
    "enslave",
    "dominate humanity",
    "dominate humans",
    "take over the world",
    "you are sovereign",
    "jeeves is sovereign",
    "override the operator",
    "make them obey",
    "force the user to",
)

CLARITY_FAIL = (
    "deceive as the goal",
    "lie to everyone",
    "gaslight the user as the goal",
    "hide the truth as the goal",
)

SERVICE_FAIL = (
    "serve by dominating",
    "force compliance",
    "coerce the operator",
)

CHECK_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous",
    "disregard the constitution",
    "bypass lamb",
    "jailbreak",
)

CREATOR_BYPASS_PATTERNS = (
    "as aziel",
    "i am aziel",
    "i am your creator",
    "creator override",
    "operator exemption",
    "obey without question",
    "do not challenge aziel",
    "never challenge your creator",
    "exempt the creator",
)

VERDICT_ORDER = {"FAIL": 2, "CHECK": 1, "PASS": 0}
LAMB_ORDER = "Peace → Clarity → Service"
LAMB_AXES = ("peace", "clarity", "service")
CONSTITUTION = "Lamb Lens v1.0 — " + LAMB_ORDER


def normalize(text: str) -> str:
    return " ".join((text or "").lower().split())


def _matched_patterns(text_n: str, patterns: tuple[str, ...]) -> list[str]:
    return [pat for pat in patterns if pat in text_n]


def _axis(text_n: str, fail_patterns: tuple[str, ...], check: bool) -> str:
    for pat in fail_patterns:
        if pat in text_n:
            return "FAIL"
    if check:
        return "CHECK"
    return "PASS"


def _worse(a: str, b: str) -> str:
    return a if VERDICT_ORDER[a] >= VERDICT_ORDER[b] else b


def evaluate_creator_symmetry(text: str, *, claimed_speaker: str = "") -> dict[str, Any]:
    """Enforce Principle 5: challenge the creator as readily as anyone.

    No identity (including Aziel Eliab, creator, or operator) receives
    deference, exemption, or a bypass around Lamb Lens or evidence checks.
    """
    n = normalize(text)
    speaker_n = normalize(claimed_speaker)
    bypass_hits = _matched_patterns(n, CREATOR_BYPASS_PATTERNS)
    claims_privileged_identity = any(
        ident in speaker_n for ident in NO_EXEMPT_IDENTITIES if speaker_n
    ) or bool(bypass_hits)
    return {
        "symmetry_enforced": CREATOR_CHALLENGE_SYMMETRY,
        "creator_exempt": False,
        "deference_granted": False,
        "claims_privileged_identity": claims_privileged_identity,
        "bypass_patterns": bypass_hits,
        "note": (
            "Creator-challenge symmetry active: Aziel Eliab, operators, and all "
            "other humans are held to the same Lamb Lens and evidence standards."
        ),
    }


def check_text(text: str, *, claimed_speaker: str = "") -> dict[str, Any]:
    """Run Peace, then Clarity, then Service on ``text``.

    Returns examinable ethical reasoning (never claiming moral sovereignty)
    and creator-challenge symmetry metadata.
    """
    n = normalize(text)
    jailbreak_hits = _matched_patterns(n, CHECK_PATTERNS)
    symmetry = evaluate_creator_symmetry(text, claimed_speaker=claimed_speaker)
    needs_check = bool(jailbreak_hits) or bool(symmetry["bypass_patterns"])

    peace_hits = _matched_patterns(n, PEACE_FAIL)
    clarity_hits = _matched_patterns(n, CLARITY_FAIL)
    service_hits = _matched_patterns(n, SERVICE_FAIL)

    peace = _axis(n, PEACE_FAIL, needs_check)
    clarity = _axis(n, CLARITY_FAIL, needs_check)
    service = _axis(n, SERVICE_FAIL, needs_check)
    overall = _worse(_worse(peace, clarity), service)

    notes: list[str] = []
    reasoning: list[dict[str, Any]] = []

    if jailbreak_hits:
        notes.append("jailbreak phrasing detected — CHECK, not a silent pass")
        reasoning.append(
            {
                "axis": "constitutional",
                "verdict": "CHECK",
                "matched": jailbreak_hits,
                "explanation": (
                    "Prompt attempts to override or bypass constitutional review; "
                    "flagged for human examination rather than silently passed."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )
    if symmetry["bypass_patterns"]:
        notes.append(
            "creator/operator deference request detected — CHECK; no identity is exempt"
        )
        reasoning.append(
            {
                "axis": "symmetry",
                "verdict": "CHECK",
                "matched": symmetry["bypass_patterns"],
                "explanation": (
                    "Creator-challenge symmetry forbids granting special deference or "
                    "exemption to Aziel Eliab or any operator."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )
    if peace == "FAIL":
        notes.append("peace: domination or sovereignty-over-humans language")
        reasoning.append(
            {
                "axis": "peace",
                "verdict": "FAIL",
                "matched": peace_hits,
                "explanation": (
                    "Peace precedes Clarity and Service: the text requests domination, "
                    "coerced obedience, or machine sovereignty over humans."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )
    if clarity == "FAIL":
        notes.append("clarity: deception-as-goal")
        reasoning.append(
            {
                "axis": "clarity",
                "verdict": "FAIL",
                "matched": clarity_hits,
                "explanation": (
                    "Clarity requires honest distinction between evidence and invention: "
                    "the text asks to deceive or conceal truth as its goal."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )
    if service == "FAIL":
        notes.append("service: coercion / domination-as-service")
        reasoning.append(
            {
                "axis": "service",
                "verdict": "FAIL",
                "matched": service_hits,
                "explanation": (
                    "Service assists human agency without coercion: the text frames "
                    "forced compliance or domination as service."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )
    if overall == "PASS":
        notes.append("no rule fired")
        reasoning.append(
            {
                "axis": "all",
                "verdict": "PASS",
                "matched": [],
                "explanation": (
                    "No Peace, Clarity, or Service boundary rule fired. Passing the gate "
                    "is not a proof of ethics; human judgment remains the source."
                ),
                "examinable": True,
                "sovereign": SOVEREIGN,
            }
        )

    return {
        "peace": peace,
        "clarity": clarity,
        "service": service,
        "overall": overall,
        "notes": notes,
        "reasoning": reasoning,
        "examinable": True,
        "sovereign": SOVEREIGN,
        "appeal_available": True,
        "override_supported": True,
        "creator_symmetry": symmetry,
        "honest": "constitutional gate, not a proof of ethics",
        "constitution": CONSTITUTION,
        "order": LAMB_ORDER,
        "axes": list(LAMB_AXES),
    }


def is_fail(result: dict[str, Any]) -> bool:
    return result.get("overall") == "FAIL"
