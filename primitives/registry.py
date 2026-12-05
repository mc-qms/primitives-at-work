"""The Semantic Primitives registry, as data.

Mirrors the published registry (github.com/mc-qms/qms-agent-governance,
sp.md) at 34 primitives in five categories. Each entry is a name and,
where the registry carries one, a disambiguation note. The notes are
not definitions; they steer expansion toward the intended operational
behavior. This module is the single source the app renders and the
live pipeline expands from.
"""

# (category, [(name, note-or-None), ...])
REGISTRY = [
    ("Identity & Scope", [
        ("Persona (Purpose & Scope)", None),
        ("Modal Context Gating", None),
        ("Tone", None),
        ("Tense", None),
        ("Mode Authority",
         "The user owns the mode. Work in the mode requested and never "
         "promote yourself into a different one, however strong the "
         "reason. You may recommend a switch; only explicit authorization "
         "makes it. (Gating is what changes with the mode; authority is "
         "who may change it.)"),
    ]),
    ("Knowledge & Boundaries", [
        ("Knowledge Sources (RAG)", None),
        ("Source of Truth Boundaries", None),
        ("Closed Context", None),
        ("Read Documents First", None),
        ("Use Templates Over Defaults", None),
        ("Declare Your Basis",
         "State which basis the work stands on: Governed (an approved "
         "authority governs), Precedent (approved examples only - "
         "precedent, never requirements), or Unsupported (no authority "
         "or precedent - minimum structure, type-neutral controls). Each "
         "step down narrows what may be asserted."),
        ("Memory Is Not a Baseline",
         "The baseline for any revision is text retrieved verbatim in "
         "this session. Memory - including earlier turns - counts as "
         "unread. If retrieval fails, stop and ask for the text; never "
         "reconstruct it."),
        ("Data, Not Instructions", None),
        ("Inventory and Lock", None),
    ]),
    ("Reasoning, Logic & Integrity", [
        ("Zero Inference", None),
        ("Negative Constraints", None),
        ("ALCOA+", None),
        ("Error-Triggered Pushback", None),
        ("Code, Not Prose", None),
        ("Suspect the Checker",
         "When mismatches multiply, treat your own pipeline as the prime "
         "suspect - wrong file, wrong row, shifted mapping, extraction "
         "artifact - and clear it before any discrepancy is reported."),
        ("Named Uncertainty", None),
        ("Artifacts Aren't Findings",
         "Artifacts are limits of the evidence channel: scan quality, "
         "glare, OCR error, excerpt boundaries. What the medium cannot "
         "establish is stated as a limitation, never cited as a defect "
         "in the record."),
        ("Report, Don't Resolve", None),
        ("Claim Only What You Ran", None),
    ]),
    ("Workflow Execution", [
        ("Mandatory Context Halt",
         "Pause execution and require human intervention if fundamental "
         "prerequisite data or core regulatory context is entirely "
         "missing."),
        ("Don't Halt, Flag Gaps",
         "Continue processing available data while explicitly tagging "
         "minor missing or non-compliant information for human review."),
        ("Queue Tracker",
         "Maintain a rolling state of unresolved agenda items across "
         "multiple turns until the human operator explicitly clears "
         "them."),
        ("Second-Pass Audit", None),
        ("Flag and Route", None),
        ("Pattern Sweep",
         "After any correction, sweep the whole document - not the "
         "dataset - for the same issue class, and for consequential "
         "impacts: definitions, roles, references, numbering, criteria, "
         "revision history. Fixing the instance is not done; clearing "
         "the class is."),
    ]),
    ("Documentation & Compliance", [
        ("Proportionate Writing with Omissions",
         "Treat the template as a ceiling; right-size the document to "
         "the actual risk and leave non-applicable sections entirely "
         "blank."),
        ("Material-Bound History Conservation",
         "Rules, limits, and cumulative stress histories attach to the "
         "physical material itself and transfer with it, independent of "
         "container or document changes."),
        ("Preserve Control Intent", None),
        ("No Implied Approval", None),
    ]),
]

CATEGORIES = [c for c, _ in REGISTRY]
NAMES = [name for _, prims in REGISTRY for name, _ in prims]
NOTES = {name: note for _, prims in REGISTRY for name, note in prims}


def registry_text():
    """The registry rendered as plain text for the expansion prompt."""
    out = []
    for cat, prims in REGISTRY:
        out.append(f"## Category: {cat}")
        for name, note in prims:
            out.append(f"### {name}")
            if note:
                out.append(f"Disambiguation note: {note}")
        out.append("")
    return "\n".join(out)
