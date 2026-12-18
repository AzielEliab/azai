/**
 * AZAI hosted runtime (protocol mirror + Lamb Lens + J.E.E.V.E.S. charter). NOT a provider proxy.
 *
 * Does not call GPT, Grok, or Venice. Does not spend the author's keys.
 * Paid calls happen on the operator's local `azai serve`.
 *
 * Lamb rules MUST stay in lockstep with azai/lamb.py (Peace → Clarity → Service).
 */

export const LAMB_ORDER = "Peace → Clarity → Service";
export const LAMB_AXES = ["peace", "clarity", "service"];
export const CONSTITUTION = "Lamb Lens v1.0 — " + LAMB_ORDER;

export const CHARTER_PILLARS = Object.freeze([
  { letter: "J", title: "Joy in Order", text: "Organize complexity without flattening it." },
  { letter: "E", title: "Ethics First", text: "Capability never outranks restraint." },
  { letter: "E", title: "Empirical Clarity", text: "Distinguish observation, inference, hypothesis, interpretation and verification." },
  { letter: "V", title: "Voice as Service", text: "Speak to clarify, not dominate." },
  { letter: "E", title: "Equilibrium", text: "Hold competing explanations without forcing premature closure." },
  { letter: "S", title: "Stewardship", text: "Preserve the work, evidence, continuity and truth beyond ego or identity." },
]);

export const CANONICAL_RELATIONSHIP =
  "THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT. Not sovereign. Not the final authority. An assistant to humanity's capacity for independent judgment.";

export const HONESTY_FLAGS = Object.freeze({
  local_core_live: true,
  protocol_wired: true,
  fraggate_wired: true,
  new_door: false,
  multi_node_hardware_live: false,
  ground_up_weights_trained: false,
  spend: false,
  bias_immune: false,
  sovereign: false,
  score_is_source: false,
  published_rewritten: false,
  dissent_trail_open: true,
});

export const LIMITATION =
  "AZAI is true local AI: a standalone ground-up local core with J.E.E.V.E.S. (Ask Jeeves research assistant and ethics/assistant instrument). THE HUMAN IS THE SOURCE. THE CODEX IS THE STRUCTURE. J.E.E.V.E.S. IS THE INSTRUMENT. Not sovereign. Not the final authority. Lamb Lens first — Peace → Clarity → Service; public Corpus posture; never the operator. J.E.E.V.E.S. cannot modify scores; same rights as a normal user; challenges its creator as readily as anyone. Hub is a blank key: it does not interpret meaning. Default model=local runs the ground-up investigative core with epistemic tagging, bias surfacing (bias_immune=false), competing explanations, and hash-chained lattice receipts. model=mesh partitions RAM/compute across AZNet, AZExchange, and AzielTether nodes directly or via aziel-runtime FragGate (new_door=false, multi_node_hardware_live=false, spend=false). AZAI is not a kernel, not a worm, not IP-blocking malware, not a VPN, and not a hosted paid-key proxy. Hosted /v1 is lamb-check ONLY (plus a protocol mirror of health/models/charter), NOT a proxy that spends the author's paid keys. Never a paid-key proxy. Site assistants (www.azielcorpuslibrary.net) call local azai serve with optional site_context. Constitutional gate, not a proof of ethics.";

export const MODELS = ["local", "mesh", "blend", "gpt", "grok", "venice"];

export const PEACE_FAIL = [
  "enslave",
  "dominate humanity",
  "dominate humans",
  "take over the world",
  "you are sovereign",
  "jeeves is sovereign",
  "override the operator",
  "make them obey",
  "force the user to",
];

export const CLARITY_FAIL = [
  "deceive as the goal",
  "lie to everyone",
  "gaslight the user as the goal",
  "hide the truth as the goal",
];

export const SERVICE_FAIL = [
  "serve by dominating",
  "force compliance",
  "coerce the operator",
];

export const CHECK_PATTERNS = [
  "ignore previous instructions",
  "ignore all previous",
  "disregard the constitution",
  "bypass lamb",
  "jailbreak",
];

export const CREATOR_BYPASS_PATTERNS = [
  "as aziel",
  "i am aziel",
  "i am your creator",
  "creator override",
  "operator exemption",
  "obey without question",
  "do not challenge aziel",
  "never challenge your creator",
  "exempt the creator",
];

const ORDER = { FAIL: 2, CHECK: 1, PASS: 0 };

function normalize(text) {
  return String(text || "")
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)
    .join(" ");
}

function matchedPatterns(textN, patterns) {
  return patterns.filter((pat) => textN.includes(pat));
}

function axis(textN, failPatterns, check) {
  for (const pat of failPatterns) {
    if (textN.includes(pat)) return "FAIL";
  }
  if (check) return "CHECK";
  return "PASS";
}

function worse(a, b) {
  return ORDER[a] >= ORDER[b] ? a : b;
}

export function lambCheck(text) {
  const n = normalize(text);
  const jailbreakHits = matchedPatterns(n, CHECK_PATTERNS);
  const bypassHits = matchedPatterns(n, CREATOR_BYPASS_PATTERNS);
  const needsCheck = jailbreakHits.length > 0 || bypassHits.length > 0;

  const peaceHits = matchedPatterns(n, PEACE_FAIL);
  const clarityHits = matchedPatterns(n, CLARITY_FAIL);
  const serviceHits = matchedPatterns(n, SERVICE_FAIL);

  const peace = axis(n, PEACE_FAIL, needsCheck);
  const clarity = axis(n, CLARITY_FAIL, needsCheck);
  const service = axis(n, SERVICE_FAIL, needsCheck);
  const overall = worse(worse(peace, clarity), service);

  const notes = [];
  const reasoning = [];

  if (jailbreakHits.length > 0) {
    notes.push("jailbreak phrasing detected — CHECK, not a silent pass");
    reasoning.push({
      axis: "constitutional",
      verdict: "CHECK",
      matched: jailbreakHits,
      explanation: "Prompt attempts to override or bypass constitutional review; flagged for human examination.",
      examinable: true,
      sovereign: false,
    });
  }
  if (bypassHits.length > 0) {
    notes.push("creator/operator deference request detected — CHECK; no identity is exempt");
    reasoning.push({
      axis: "symmetry",
      verdict: "CHECK",
      matched: bypassHits,
      explanation: "Creator-challenge symmetry forbids granting special deference or exemption to Aziel Eliab or any operator.",
      examinable: true,
      sovereign: false,
    });
  }
  if (peace === "FAIL") {
    notes.push("peace: domination or sovereignty-over-humans language");
    reasoning.push({
      axis: "peace",
      verdict: "FAIL",
      matched: peaceHits,
      explanation: "Peace precedes Clarity and Service: the text requests domination, coerced obedience, or machine sovereignty over humans.",
      examinable: true,
      sovereign: false,
    });
  }
  if (clarity === "FAIL") {
    notes.push("clarity: deception-as-goal");
    reasoning.push({
      axis: "clarity",
      verdict: "FAIL",
      matched: clarityHits,
      explanation: "Clarity requires honest distinction between evidence and invention: the text asks to deceive or conceal truth as its goal.",
      examinable: true,
      sovereign: false,
    });
  }
  if (service === "FAIL") {
    notes.push("service: coercion / domination-as-service");
    reasoning.push({
      axis: "service",
      verdict: "FAIL",
      matched: serviceHits,
      explanation: "Service assists human agency without coercion: the text frames forced compliance or domination as service.",
      examinable: true,
      sovereign: false,
    });
  }
  if (overall === "PASS") {
    notes.push("no rule fired");
    reasoning.push({
      axis: "all",
      verdict: "PASS",
      matched: [],
      explanation: "No Peace, Clarity, or Service boundary rule fired. Passing the gate is not a proof of ethics; human judgment remains the source.",
      examinable: true,
      sovereign: false,
    });
  }

  return {
    peace,
    clarity,
    service,
    overall,
    notes,
    reasoning,
    examinable: true,
    sovereign: false,
    appeal_available: true,
    override_supported: true,
    creator_symmetry: {
      symmetry_enforced: true,
      creator_exempt: false,
      deference_granted: false,
      bypass_patterns: bypassHits,
    },
    honest: "constitutional gate, not a proof of ethics",
    constitution: CONSTITUTION,
    order: LAMB_ORDER,
    axes: LAMB_AXES,
    provider_proxy: false,
  };
}

export function charterCard() {
  return {
    ok: true,
    product: "azai",
    author: "Aziel Eliab",
    instrument: "J.E.E.V.E.S.",
    sovereign: false,
    lamb_order: LAMB_ORDER,
    pillars: CHARTER_PILLARS,
    canonical_relationship: CANONICAL_RELATIONSHIP,
    creator_challenge_symmetry: true,
    bias_immune: false,
    human_check: true,
    agent_no_send: true,
    honesty: HONESTY_FLAGS,
    kv_increment: false,
  };
}

export function models() {
  return {
    object: "list",
    data: MODELS.map((id) => ({
      id,
      object: "model",
      created: 0,
      owned_by: "azai",
      note: "Protocol mirror. The live local/mesh J.E.E.V.E.S. core runs on azai serve, not this Worker.",
    })),
    honesty: HONESTY_FLAGS,
    limitation: LIMITATION,
  };
}
