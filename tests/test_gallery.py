import base64
import json
import json as jsonlib  # alias: fake_put's kwarg shadows `json`

from primitives.gallery import (is_blocked, known_industries,
                                load_published, normalize, save_pending)
from primitives.gallery_seed import SEED
from primitives.registry import NAMES as ALL_NAMES


class FakeResp:
    def __init__(self, status_code=200, text="", payload=None):
        self.status_code = status_code
        self.text = text
        self._payload = payload

    def json(self):
        return self._payload

    def raise_for_status(self):
        assert self.status_code < 300, self.status_code


def test_seed_is_complete():
    assert len(SEED) == 1
    entry = SEED[0]
    assert entry["industry"] == "Funeral Homes"
    assert set(entry["expansions"]) == set(ALL_NAMES)
    assert "General Price List" in entry["expansions"][
        "Negative Constraints"]


def test_normalize_and_blocklist():
    assert normalize("  Funeral   Homes ") == "funeral homes"
    assert is_blocked("Human Trafficking")
    assert is_blocked("porn production")
    assert not is_blocked("funeral homes")


def test_load_published_failure_is_empty():
    def boom(url, timeout=None):
        raise RuntimeError("offline")
    assert load_published(get=boom) == []


def test_save_pending_round_trip_and_duplicate():
    store = {}

    def fake_get(url, headers=None, timeout=None):
        if "raw.githubusercontent" in url:
            return FakeResp(404)
        if "pending.json" in url:
            if not store:
                return FakeResp(404)
            content = base64.b64encode(
                json.dumps(store["entries"]).encode()).decode()
            return FakeResp(200, payload={"content": content,
                                          "sha": "abc"})
        return FakeResp(404)

    def fake_put(url, headers=None, json=None, timeout=None):
        store["entries"] = jsonlib.loads(
            base64.b64decode(json["content"]).decode())
        return FakeResp(201, payload={})

    expansions = {name: "x" for name in ALL_NAMES}
    outcome = save_pending("tok", "Dentistry", expansions, "clean",
                           get=fake_get, put=fake_put)
    assert outcome == "saved"
    assert store["entries"][0]["industry"] == "Dentistry"

    outcome = save_pending("tok", "  dentistry ", expansions, "clean",
                           get=fake_get, put=fake_put)
    assert outcome == "duplicate"

    outcome = save_pending("tok", "Drug Cartel Logistics", expansions,
                           "clean", get=fake_get, put=fake_put)
    assert outcome == "blocked"


def test_known_industries():
    a = [{"industry": "Dentistry"}]
    b = [{"industry": "Funeral Homes"}]
    assert known_industries(a, b) == {"dentistry", "funeral homes"}
