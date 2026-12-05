"""Primitives at Work - live expansion pipeline.

One input (an industry), one function (expand), one output (the 34
primitives in that industry's dialect). The exhibits are fixed text;
this module is only for industries a visitor types in.

Pipeline, following the governed shape of the fleet:

  1. EXPAND - one model call expands every primitive against the
     registry text, in a rigid per-primitive block format.
  2. GATE (in code) - the response must cover all 34 registry names,
     exactly once each. Anything else is not an expansion and is
     never rendered.
  3. AUDIT - a second call compares each expansion against the
     primitive's name and disambiguation note and flags drift:
     meaning changed, rule softened into generic advice, or industry
     decoration replacing the rule.
  4. REPAIR - one bounded re-expansion of the flagged primitives
     only. Repaired entries are re-gated in code before assembly.

The model writes; code decides what may be shown.
"""

import json
import re
import urllib.request

from .registry import NAMES, NOTES, registry_text

DEFAULT_MODEL = "openai/gpt-6-luna"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

BLOCK_RE = re.compile(r"^###\s+(.+?)\s*$", re.MULTILINE)
FLAG_RE = re.compile(r"^FLAG:\s*(.+?)\s*$", re.MULTILINE)


def _post(url, headers, payload):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _chat(api_key, system_prompt, user_text, model=DEFAULT_MODEL,
          temperature=0.3, post=None):
    """One model call. `post` is injectable so tests run offline."""
    post = post or _post
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
        ],
    }
    data = post(OPENROUTER_URL, headers, payload)
    return data["choices"][0]["message"]["content"]


def parse_expansions(text):
    """Parse '### <Primitive Name>' blocks into {name: expansion}.

    Returns the dict only when it covers every registry name exactly
    once; otherwise returns None (the gate).
    """
    parts = BLOCK_RE.split(text)
    # parts: [prelude, name1, body1, name2, body2, ...]
    if len(parts) < 3 or len(parts) % 2 == 0:
        return None
    out = {}
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        body = parts[i + 1].strip()
        if name in out or not body:
            return None
        out[name] = body
    if set(out) != set(NAMES):
        return None
    return out


def parse_flags(text):
    """Parse the audit response into a list of flagged primitive names."""
    if "CLEAN" in text and "FLAG:" not in text:
        return []
    flags = []
    for m in FLAG_RE.finditer(text):
        name = m.group(1).strip()
        if name in NAMES and name not in flags:
            flags.append(name)
    return flags


def _expand_user_text(industry, names=None):
    names = names or NAMES
    lines = [
        f"Industry: {industry}",
        "",
        "Expand each primitive below into that industry's working "
        "dialect. Output format, exactly:",
        "",
        "### <Primitive Name>",
        "<the expansion, 1-3 sentences>",
        "",
        "One block per primitive, in the order given, every primitive "
        "present, no other text.",
        "",
        "The registry:",
        "",
    ]
    reg = registry_text()
    if names is NAMES:
        lines.append(reg)
    else:
        keep = []
        current = None
        for line in reg.split("\n"):
            if line.startswith("### "):
                current = line[4:].strip() in names
            if current or line.startswith("## Category:"):
                keep.append(line)
        lines.append("\n".join(keep))
    return "\n".join(lines)


def _audit_user_text(industry, expansions):
    lines = [
        f"Industry: {industry}",
        "",
        "Expansions to audit:",
        "",
    ]
    for name in NAMES:
        note = NOTES.get(name)
        lines.append(f"### {name}")
        if note:
            lines.append(f"Registry note: {note}")
        lines.append(f"Expansion: {expansions[name]}")
        lines.append("")
    return "\n".join(lines)


def expand_industry(industry, api_key, expand_prompt, audit_prompt,
                    model=DEFAULT_MODEL, post=None):
    """Run the pipeline. Returns (expansions dict, status string).

    Status is one of: "clean" (audit passed), "repaired" (drift was
    flagged and re-expanded), "unrepaired" (drift flagged, repair did
    not gate - original expansions kept, disclosed to the caller), or
    "failed" (the expansion itself did not gate; nothing to show).
    """
    raw = _chat(api_key, expand_prompt, _expand_user_text(industry),
                model=model, post=post)
    expansions = parse_expansions(raw)
    if expansions is None:
        return None, "failed"

    if not audit_prompt:
        return expansions, "clean"

    audit_raw = _chat(api_key, audit_prompt,
                      _audit_user_text(industry, expansions),
                      model=model, temperature=0, post=post)
    flags = parse_flags(audit_raw)
    if not flags:
        return expansions, "clean"

    repair_raw = _chat(
        api_key, expand_prompt,
        _expand_user_text(industry, names=flags),
        model=model, post=post)
    repaired = parse_subset(repair_raw, flags) if repair_raw else None
    if repaired is None:
        return expansions, "unrepaired"
    expansions.update(repaired)
    return expansions, "repaired"


def parse_subset(text, names):
    """Parse blocks for a subset of primitives (used for repairs)."""
    parts = BLOCK_RE.split(text)
    if len(parts) < 3 or len(parts) % 2 == 0:
        return None
    out = {}
    for i in range(1, len(parts), 2):
        name = parts[i].strip()
        body = parts[i + 1].strip()
        if name not in names or name in out or not body:
            return None
        out[name] = body
    if set(out) != set(names):
        return None
    return out
