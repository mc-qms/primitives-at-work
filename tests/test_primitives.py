import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from primitives import core
from primitives.exhibits import EXHIBITS
from primitives.registry import NAMES, NOTES, REGISTRY


def test_registry_shape():
    assert len(NAMES) == 34
    assert len(set(NAMES)) == 34
    assert [len(p) for _, p in REGISTRY] == [5, 9, 10, 6, 4]
    noted = {n for n, note in NOTES.items() if note}
    assert noted == {
        "Mode Authority", "Declare Your Basis", "Memory Is Not a Baseline",
        "Suspect the Checker", "Artifacts Aren't Findings", "Pattern Sweep",
        "Mandatory Context Halt", "Don't Halt, Flag Gaps", "Queue Tracker",
        "Proportionate Writing with Omissions",
        "Material-Bound History Conservation",
    }


def test_exhibits_complete():
    assert set(EXHIBITS) == {"Biopharma", "Aerospace", "Farming"}
    for industry, expansions in EXHIBITS.items():
        assert set(expansions) == set(NAMES), industry
        assert all(len(v) > 40 for v in expansions.values()), industry


def _full_text(overrides=None):
    overrides = overrides or {}
    blocks = []
    for name in NAMES:
        blocks.append(f"### {name}")
        blocks.append(overrides.get(name, f"Expansion for {name}."))
    return "\n".join(blocks)


def test_parse_gate():
    assert core.parse_expansions(_full_text()) is not None
    missing = "\n".join(_full_text().split("\n")[:-2])
    assert core.parse_expansions(missing) is None
    dup = _full_text() + "\n### Tone\nAgain."
    assert core.parse_expansions(dup) is None


def test_parse_flags():
    assert core.parse_flags("CLEAN") == []
    assert core.parse_flags("FLAG: Tone\nFLAG: Zero Inference") == [
        "Tone", "Zero Inference"]
    assert core.parse_flags("FLAG: Not A Primitive") == []


def _fake_post_factory(responses):
    calls = {"n": 0}

    def fake_post(url, headers, payload):
        text = responses[calls["n"]]
        calls["n"] += 1
        return {"choices": [{"message": {"content": text}}]}

    return fake_post, calls


def test_pipeline_clean():
    post, calls = _fake_post_factory([_full_text(), "CLEAN"])
    out, status = core.expand_industry(
        "dentistry", "key", "expand-prompt", "audit-prompt", post=post)
    assert status == "clean"
    assert set(out) == set(NAMES)
    assert calls["n"] == 2


def test_pipeline_repair():
    drifted = _full_text({"Tone": "Be super friendly and upbeat!!!"})
    repair = "### Tone\nRegulated prose, plainly stated."
    post, calls = _fake_post_factory([drifted, "FLAG: Tone", repair])
    out, status = core.expand_industry(
        "dentistry", "key", "expand-prompt", "audit-prompt", post=post)
    assert status == "repaired"
    assert out["Tone"] == "Regulated prose, plainly stated."
    assert calls["n"] == 3


def test_pipeline_gate_failure():
    post, _ = _fake_post_factory(["no blocks here"])
    out, status = core.expand_industry(
        "dentistry", "key", "expand-prompt", "audit-prompt", post=post)
    assert out is None and status == "failed"
