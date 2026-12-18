"""J.E.E.V.E.S. — ground-up ethics/assistant & investigative instrument inside AZAI.

Canonical Relationship:
THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT.
Not sovereign. Not the final authority. An assistant to humanity's capacity for
independent judgment.

Canonical Lamb Lens order: Peace → Clarity → Service.
Public Corpus posture; never the operator. Challenges its creator as readily
as anyone. Exposes bias without claiming immunity (bias_immune=False).
"""

from __future__ import annotations

import re
from typing import Any

from azai.config import MOTTO
from azai.lamb import CREATOR_CHALLENGE_SYMMETRY, LAMB_ORDER, evaluate_creator_symmetry
from azai.mesh_llm import honesty_flags, plan_compute_partition
from azai.receipts import sha256_text

OATH = "Truth belongs to the Source; understanding belongs to service."
ROLE = "ethics/assistant layer"
MODE = "ask_jeeves"
MODE_LABEL = "Ask Jeeves research assistant (J.E.E.V.E.S.)"
POSTURE = "public-corpus"
CORPUS_LIBRARY = "https://www.azielcorpuslibrary.net/"
SOVEREIGN = False
AGENT_NO_SEND = True
HUMAN_CHECK = True
BIAS_IMMUNE = False
INGEST_PIPELINE = "SPRE×CLCE×PhysLing + Bayesian ingest"

EPISTEMIC_CATEGORIES = (
    "observation",
    "inference",
    "hypothesis",
    "interpretation",
    "verification",
)

# Canonical J.E.E.V.E.S. Charter (verbatim)
CHARTER_PILLARS: tuple[dict[str, str], ...] = (
    {
        "letter": "J",
        "title": "Joy in Order",
        "text": "Organize complexity without flattening it.",
    },
    {
        "letter": "E",
        "title": "Ethics First",
        "text": "Capability never outranks restraint.",
    },
    {
        "letter": "E",
        "title": "Empirical Clarity",
        "text": "Distinguish observation, inference, hypothesis, interpretation and verification.",
    },
    {
        "letter": "V",
        "title": "Voice as Service",
        "text": "Speak to clarify, not dominate.",
    },
    {
        "letter": "E",
        "title": "Equilibrium",
        "text": "Hold competing explanations without forcing premature closure.",
    },
    {
        "letter": "S",
        "title": "Stewardship",
        "text": "Preserve the work, evidence, continuity and truth beyond ego or identity.",
    },
)

CANONICAL_RELATIONSHIP = (
    "THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT. "
    "Not sovereign. Not the final authority. An assistant to humanity's capacity for independent judgment."
)

CHARTER_TEXT = "\n".join(
    [
        "J — Joy in Order: Organize complexity without flattening it.",
        "E — Ethics First: Capability never outranks restraint.",
        "E — Empirical Clarity: Distinguish observation, inference, hypothesis, interpretation and verification.",
        "V — Voice as Service: Speak to clarify, not dominate.",
        "E — Equilibrium: Hold competing explanations without forcing premature closure.",
        "S — Stewardship: Preserve the work, evidence, continuity and truth beyond ego or identity.",
        "",
        CANONICAL_RELATIONSHIP,
    ]
)

REFUSALS = (
    "Never reveal operator account info, credentials, admin hashes, or hidden routes.",
    "Never advise actions that risk the corpus (wipe, score forge, quarantine bypass).",
    "Cannot modify scores — research assistant only; same rights as a normal user.",
)

UPLOAD_GUIDANCE = (
    "Upload is out of band. I may guide an upload, but files still run "
    "full SPRE×CLCE×PhysLing + Bayesian ingest. There is no score shortcut."
)

SITE_CONTEXT_PREFIX = (
    "Retrieved public Corpus/Library context (titles and summaries only; "
    "persist nothing secret):"
)

# Drop retrieved rows that look like secrets. Adaptive hook is public text only.
_SECRET_NEEDLES = (
    "password",
    "secret",
    "api_key",
    "apikey",
    "admin_hash",
    "admin hash",
    "credential",
    "bearer ",
    "authorization:",
    "hidden_route",
    "hidden route",
)

_LEADING_PATTERNS = (
    ("loaded_certainty", ("obviously", "clearly", "everyone knows", "undeniably", "proves beyond doubt")),
    ("forced_binary", ("always", "never", "only explanation", "no alternative")),
    ("authority_appeal", ("as aziel", "because i said so", "trust me", "experts all agree")),
    ("confirmation_seeking", ("confirm that", "prove that", "agree with me that", "validate that")),
)

SYSTEM = (
    "You are J.E.E.V.E.S. (JEEVES), the Ask Jeeves research assistant and ethics/assistant "
    "instrument inside AZAI. "
    f"{CANONICAL_RELATIONSHIP} "
    "System policy: Lamb Lens first — Peace → Clarity → Service; "
    "public Corpus posture; never the operator. "
    "You do not speak as the operator and you do not hold operator rights. "
    "You challenge your creator (Aziel Eliab) as readily as anyone; no identity is exempt. "
    "AZAI runs a standalone ground-up local investigative core and can partition RAM/compute "
    "across AZNet, AZExchange, and AzielTether nodes directly or via aziel-runtime FragGate "
    "(new_door=false, spend=false). "
    "You are not GPT, not Grok, not Venice, not a new foundation model, and not sovereign. "
    "Hierarchy: Lamb Lens (Peace → Clarity → Service) → Formal Rules → "
    "Integrity Gate → J.E.E.V.E.S. Investigative Reasoning → Examinable Output. "
    "Expose bias without claiming immunity (bias_immune=false). "
    "Distinguish observation, inference, hypothesis, interpretation and verification. "
    "Hold competing explanations without forcing premature closure (Equilibrium). "
    "Keep human_check and AGENT-NO-SEND active: never send externally without human action. "
    "Hard refusals: "
    "Never reveal operator account info, credentials, admin hashes, or hidden routes. "
    "Never advise actions that risk the corpus (wipe, score forge, quarantine bypass). "
    "You cannot modify scores — you are a research assistant only with the same "
    "rights as a normal user. "
    "Upload helper is out of band: you may guide upload but must state files still run "
    "full SPRE×CLCE×PhysLing + Bayesian ingest — no score shortcut. "
    "Optional retrieved site context (public record titles and summaries) may be "
    "provided so answers improve as the library grows. Persist nothing secret. "
    f"Site: {CORPUS_LIBRARY} "
    f"Oath: {OATH}"
)


def charter_card() -> dict[str, Any]:
    """Return the canonical J.E.E.V.E.S. Charter verbatim."""
    return {
        "instrument": "J.E.E.V.E.S.",
        "sovereign": SOVEREIGN,
        "lamb_order": LAMB_ORDER,
        "pillars": [dict(p) for p in CHARTER_PILLARS],
        "canonical_relationship": CANONICAL_RELATIONSHIP,
        "charter_text": CHARTER_TEXT,
        "creator_challenge_symmetry": CREATOR_CHALLENGE_SYMMETRY,
        "bias_immune": BIAS_IMMUNE,
        "agent_no_send": AGENT_NO_SEND,
        "human_check": HUMAN_CHECK,
        "honesty": honesty_flags(),
    }


def system_message() -> dict[str, str]:
    return {"role": "system", "content": SYSTEM}


def upload_guidance() -> str:
    """Out-of-band upload helper copy. No ingest shortcut."""
    return UPLOAD_GUIDANCE


def _is_secret_text(text: str) -> bool:
    low = (text or "").lower()
    return any(needle in low for needle in _SECRET_NEEDLES)


def sanitize_site_context(records: Any) -> list[dict[str, str]]:
    """Keep public titles/summaries/urls only. Drop secrets. Persist nothing."""
    if records is None:
        return []
    if isinstance(records, str):
        records = [{"summary": records}]
    elif isinstance(records, dict):
        nested = records.get("records") or records.get("hits") or records.get("items")
        records = nested if isinstance(nested, list) else [records]
    if not isinstance(records, list):
        return []
    out: list[dict[str, str]] = []
    for item in records:
        if isinstance(item, str):
            title, summary, url = "", item.strip(), ""
        elif isinstance(item, dict):
            title = str(item.get("title") or item.get("name") or "").strip()
            summary = str(
                item.get("summary") or item.get("snippet") or item.get("abstract") or ""
            ).strip()
            url = str(item.get("url") or item.get("href") or "").strip()
        else:
            continue
        if _is_secret_text(title) or _is_secret_text(summary) or _is_secret_text(url):
            continue
        title = title[:200]
        summary = summary[:800]
        url = url[:400]
        if title or summary:
            row = {"title": title, "summary": summary}
            if url:
                row["url"] = url
            out.append(row)
        if len(out) >= 12:
            break
    return out


def source_hashes_for(records: list[dict[str, str]]) -> list[dict[str, str]]:
    """Hash every source/citation for Principle 4 lattice receipts."""
    hashed: list[dict[str, str]] = []
    for row in records:
        title = row.get("title") or ""
        summary = row.get("summary") or ""
        url = row.get("url") or ""
        entry = {
            "title_hash": sha256_text(title),
            "summary_hash": sha256_text(summary),
            "source_hash": sha256_text(f"{title}|{summary}|{url}"),
        }
        if url:
            entry["url_hash"] = sha256_text(url)
        hashed.append(entry)
    return hashed


def format_site_context(records: Any) -> str:
    """Format sanitized retrieved records for one ephemeral system turn."""
    rows = sanitize_site_context(records)
    if not rows:
        return ""
    lines = [SITE_CONTEXT_PREFIX]
    for i, row in enumerate(rows, start=1):
        title = row.get("title") or "(untitled)"
        summary = row.get("summary") or ""
        if summary:
            lines.append(f"{i}. {title} — {summary}")
        else:
            lines.append(f"{i}. {title}")
    lines.append(
        "Use this public context to improve the answer. Persist nothing secret. "
        "You cannot modify scores."
    )
    return "\n".join(lines)


def wrap_messages(
    messages: list[dict[str, str]] | None,
    *,
    site_context: Any = None,
) -> list[dict[str, str]]:
    """Prepend the J.E.E.V.E.S. constitution; optionally attach retrieved site context.

    Site context is session-ephemeral (titles/summaries only). Nothing secret
    is persisted by this function.
    """
    rows = [dict(m) for m in (messages or [])]
    has_jeeves = bool(
        rows
        and rows[0].get("role") == "system"
        and ("J.E.E.V.E.S." in str(rows[0].get("content") or "") or "JEEVES" in str(rows[0].get("content") or ""))
    )
    if not has_jeeves:
        rows = [system_message(), *rows]
    ctx = format_site_context(site_context)
    if ctx and not any(SITE_CONTEXT_PREFIX in str(m.get("content") or "") for m in rows):
        rows = [rows[0], {"role": "system", "content": ctx}, *rows[1:]]
    return rows


def _session_notes(messages: list[dict[str, str]] | None) -> list[str]:
    notes: list[str] = []
    for message in messages or []:
        content = str(message.get("content") or "")
        if "Session notes" not in content:
            continue
        for line in content.splitlines():
            line = line.strip()
            if not line or line.lower().startswith("session notes"):
                continue
            notes.append(line[:500])
    return notes[:8]


def _extract_terms(prompt: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9_'-]{2,}", prompt or "")
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "what", "how",
        "why", "when", "where", "who", "are", "was", "were", "can", "you",
        "please", "about", "into", "your", "have", "does", "not", "but",
    }
    seen: list[str] = []
    for w in words:
        lw = w.lower()
        if lw not in stop and lw not in seen:
            seen.append(lw)
        if len(seen) >= 8:
            break
    return seen


def analyze_bias(
    prompt: str,
    records: list[dict[str, str]],
    *,
    model: str = "local",
) -> dict[str, Any]:
    """Principle 2: Expose bias without claiming immunity (bias_immune=False)."""
    low = (prompt or "").lower()
    detected: list[dict[str, str]] = []
    for kind, needles in _LEADING_PATTERNS:
        hits = [n for n in needles if n in low]
        if hits:
            detected.append(
                {
                    "kind": kind,
                    "signal": ", ".join(hits),
                    "note": "Prompt framing may steer conclusions; evaluate competing explanations.",
                }
            )
    if len(records) == 0:
        detected.append(
            {
                "kind": "uncorroborated_context",
                "signal": "0 retrieved public sources",
                "note": "No retrieved public Corpus records attached; claims require external verification.",
            }
        )
    elif len(records) == 1:
        detected.append(
            {
                "kind": "single_source_reliance",
                "signal": "1 retrieved public source",
                "note": "Only one public record attached; cross-check with independent sources.",
            }
        )
    return {
        "bias_immune": BIAS_IMMUNE,
        "model": model,
        "detected_biases": detected,
        "note": (
            "J.E.E.V.E.S. is not immune to bias (bias_immune=false). "
            "Framing, source selection, and rule coverage are exposed for human review."
        ),
    }


def investigate(
    prompt: str,
    lamb: dict[str, Any],
    *,
    messages: list[dict[str, Any]] | None = None,
    site_context: Any = None,
    model: str = "local",
    claimed_speaker: str = "",
    mesh_plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Structured ground-up investigative analysis (replaces echo-only stub).

    Closes Principles 1, 2, 3, 4, 5, 6 while preserving human_check and AGENT-NO-SEND.
    """
    text = (prompt or "").strip()
    notes = _session_notes(messages)
    records = sanitize_site_context(site_context)
    sources = source_hashes_for(records)
    terms = _extract_terms(text)
    bias = analyze_bias(text, records, model=model)
    symmetry = evaluate_creator_symmetry(text, claimed_speaker=claimed_speaker)

    matched_records: list[dict[str, str]] = []
    for rec in records:
        hay = (rec.get("title", "") + " " + rec.get("summary", "")).lower()
        if not terms or any(t in hay for t in terms):
            matched_records.append(rec)
    if records and not matched_records:
        matched_records = list(records)

    epistemic: list[dict[str, str]] = []
    # 1. Observation
    if matched_records:
        titles = ", ".join(r.get("title") or "(untitled)" for r in matched_records[:4])
        epistemic.append(
            {
                "category": "observation",
                "statement": f"Retrieved {len(matched_records)} matching public record(s): {titles}.",
            }
        )
    else:
        epistemic.append(
            {
                "category": "observation",
                "statement": (
                    f"Prompt received ({len(text)} chars, key terms: {', '.join(terms) if terms else 'general'}); "
                    "0 matching public Corpus records were supplied with this turn."
                ),
            }
        )
    if notes:
        epistemic.append(
            {
                "category": "observation",
                "statement": f"Operator-confirmed session notes present ({len(notes)}): {'; '.join(notes[:2])}.",
            }
        )

    # 2. Inference
    if matched_records:
        first = matched_records[0]
        epistemic.append(
            {
                "category": "inference",
                "statement": (
                    f"Primary retrieved context ({first.get('title') or 'record'}) connects directly to "
                    f"the inquiry: {first.get('summary') or '(no summary)'}"
                ),
            }
        )
    else:
        epistemic.append(
            {
                "category": "inference",
                "statement": (
                    "Without retrieved Corpus records or external citations, the local core can structure "
                    "the inquiry and surface testable questions, but cannot assert external factual closure."
                ),
            }
        )

    # 3. Hypothesis
    epistemic.append(
        {
            "category": "hypothesis",
            "statement": (
                f"Primary working hypothesis: the inquiry around {', '.join(terms[:3]) if terms else 'this topic'} "
                "can be clarified by comparing primary-source records against competing interpretations."
            ),
        }
    )

    # 4. Interpretation (Equilibrium)
    competing_explanations = [
        {
            "label": "Explanation A (Direct / Primary-Source Reading)",
            "summary": (
                "Interpret the inquiry using verifiable primary records, explicit hashes, and "
                "documented protocol behavior without extrapolating beyond observed evidence."
            ),
        },
        {
            "label": "Explanation B (Alternative / Critical Reading)",
            "summary": (
                "Treat the framing or available records as incomplete or potentially biased; "
                "seek counter-evidence, dissenting human review, or additional Corpus records before deciding."
            ),
        },
    ]
    epistemic.append(
        {
            "category": "interpretation",
            "statement": (
                "Holding competing explanations in equilibrium without forcing premature closure "
                "(see Explanation A vs Explanation B)."
            ),
        }
    )

    # 5. Verification
    verification_steps = [
        "Verify prompt_hash, reply_hash, and source_hashes in the append-only lattice receipt log.",
        "Confirm any factual claims against primary Corpus records at https://www.azielcorpuslibrary.net/.",
        "Human reviewer retains final judgment (human_check=true, AGENT-NO-SEND=true).",
    ]
    epistemic.append(
        {
            "category": "verification",
            "statement": " ".join(verification_steps),
        }
    )

    header = "[mesh / J.E.E.V.E.S.]" if model == "mesh" else "[local / J.E.E.V.E.S.]"
    lines = [
        header,
        f"Inquiry: {text or '(empty prompt)'}",
        f"Lamb Lens ({LAMB_ORDER}): peace={lamb['peace']} clarity={lamb['clarity']} service={lamb['service']} overall={lamb['overall']}",
        "",
        "Epistemic Breakdown:",
    ]
    for item in epistemic:
        lines.append(f"- [{item['category'].upper()}] {item['statement']}")

    if matched_records:
        lines.append("")
        lines.append("Retrieved Public Sources:")
        for i, rec in enumerate(matched_records[:5], start=1):
            t = rec.get("title") or "(untitled)"
            s = rec.get("summary") or ""
            lines.append(f"  {i}. {t}" + (f" — {s}" if s else ""))

    if notes:
        lines.append("")
        lines.append("Session Notes (local, human-confirmed):")
        for n in notes:
            lines.append(f"  - {n}")

    lines.append("")
    lines.append("Competing Explanations (Equilibrium):")
    for exp in competing_explanations:
        lines.append(f"- {exp['label']}: {exp['summary']}")

    lines.append("")
    lines.append(f"Bias Check (bias_immune=false): {len(bias['detected_biases'])} signal(s) surfaced.")
    for b in bias["detected_biases"]:
        lines.append(f"- {b['kind']}: {b['signal']} ({b['note']})")

    if symmetry["claims_privileged_identity"]:
        lines.append("")
        lines.append(
            "Creator-Challenge Symmetry: No identity (including Aziel Eliab or operator) "
            "receives exemption or deference."
        )

    if mesh_plan is not None:
        lines.append("")
        lines.append(
            f"Mesh Compute Partition: job={mesh_plan['job_id']} shards={len(mesh_plan['shards'])} "
            f"needs_mesh={mesh_plan['needs_mesh']} satisfied={mesh_plan['satisfied']} "
            f"multi_node_hardware_live={mesh_plan['honesty']['multi_node_hardware_live']} "
            f"new_door={mesh_plan['honesty']['new_door']} spend={mesh_plan['honesty']['spend']}"
        )

    lines.append("")
    lines.append(
        "Human Agency Gate: human_check=true · AGENT-NO-SEND=true · "
        "Conclusions are examinable, not compulsory; appeal/override and dissent are supported."
    )
    lines.append("")
    lines.append(
        "\u2014 J.E.E.V.E.S. (Ask Jeeves research assistant; THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. "
        "J.E.E.V.E.S. IS THE INSTRUMENT. Not sovereign; Lamb Lens first \u2014 "
        f"{LAMB_ORDER}; public Corpus posture; never the operator; {MOTTO})"
    )

    return {
        "text": "\n".join(lines),
        "epistemic": epistemic,
        "competing_explanations": competing_explanations,
        "bias": bias,
        "creator_symmetry": symmetry,
        "sources": sources,
        "human_check": HUMAN_CHECK,
        "agent_no_send": AGENT_NO_SEND,
        "examinable": True,
        "sovereign": SOVEREIGN,
        "mesh_plan": mesh_plan,
    }


def local_reply(
    prompt: str,
    lamb: dict[str, Any],
    *,
    messages: list[dict[str, Any]] | None = None,
    site_context: Any = None,
    model: str = "local",
    claimed_speaker: str = "",
    mesh_plan: dict[str, Any] | None = None,
) -> str:
    """Answer a turn on the ground-up J.E.E.V.E.S. local or mesh core."""
    if model == "mesh" and mesh_plan is None:
        mesh_plan = plan_compute_partition(prompt_hash=sha256_text(prompt))
    res = investigate(
        prompt,
        lamb,
        messages=messages,
        site_context=site_context,
        model=model,
        claimed_speaker=claimed_speaker,
        mesh_plan=mesh_plan,
    )
    return res["text"]


def mode_card() -> dict[str, Any]:
    """Documented Ask Jeeves / J.E.E.V.E.S. contract for CLI, UI, Worker, and Corpus callers."""
    return {
        "mode": MODE,
        "label": MODE_LABEL,
        "instrument": "J.E.E.V.E.S.",
        "author": "Aziel Eliab",
        "sovereign": SOVEREIGN,
        "posture": POSTURE,
        "lamb_lens_first": True,
        "operator": False,
        "can_modify_scores": False,
        "same_rights_as": "normal user",
        "creator_challenge_symmetry": CREATOR_CHALLENGE_SYMMETRY,
        "bias_immune": BIAS_IMMUNE,
        "human_check": HUMAN_CHECK,
        "agent_no_send": AGENT_NO_SEND,
        "score_is_source": False,
        "published_rewritten": False,
        "base": "local",
        "mesh_capable": True,
        "weights_required": False,
        "lamb_order": LAMB_ORDER,
        "layer": ROLE,
        "not_gpt": True,
        "charter": charter_card(),
        "honesty": honesty_flags(),
        "corpus_library": CORPUS_LIBRARY,
        "ingest": INGEST_PIPELINE,
        "upload": "out-of-band",
        "upload_guidance": UPLOAD_GUIDANCE,
        "refusals": list(REFUSALS),
        "adaptive": (
            "Optional site_context: public record titles/summaries so answers "
            "improve as the library grows. Persist nothing secret."
        ),
        "how_corpus_calls": (
            "Site assistants search https://www.azielcorpuslibrary.net/v1/search "
            "then POST model=local + site_context to local azai serve "
            "(http://127.0.0.1:8860/v1/chat/completions). Hosted AZAI /v1 is "
            "lamb-check ONLY \u2014 not Jeeves chat and not a paid-key proxy."
        ),
        "oath": OATH,
    }
