"""The gallery: visitor-saved expansions, held in a separate data
repo so a save never redeploys this app.

Flow: a live run that passes the fidelity audit (clean or repaired)
may be saved. Saves land in pending.json in the data repo - nothing
is public until the author moves it to gallery.json. The app reads
gallery.json from the data repo's raw URL; the seed entry ships with
the app itself.
"""
import base64
import json
import re

import requests

DATA_REPO = "mc-qms/primitives-at-work-gallery"
PUBLISHED = "gallery.json"
PENDING = "pending.json"

# A screen door, not the lock - the lock is pending review. These
# keep the grossest industries out of the author's review pile.
BLOCKED = ("traffick", "porn", "cartel", "brothel", "escort")


def normalize(industry):
    return re.sub(r"\s+", " ", (industry or "").strip()).casefold()


def is_blocked(industry):
    n = normalize(industry)
    return any(b in n for b in BLOCKED)


def known_industries(*entry_lists):
    seen = set()
    for entries in entry_lists:
        for e in entries or []:
            seen.add(normalize(e.get("industry", "")))
    return seen


def load_published(repo=DATA_REPO, get=None):
    """Published gallery entries from the data repo; [] on any
    failure (the seed still renders)."""
    get = get or requests.get
    try:
        r = get(f"https://raw.githubusercontent.com/{repo}/main/"
                f"{PUBLISHED}", timeout=15)
        if r.status_code != 200:
            return []
        data = json.loads(r.text)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _read_file(token, repo, path, get=None):
    """(entries, sha) for a JSON list file via the contents API."""
    get = get or requests.get
    r = get(f"https://api.github.com/repos/{repo}/contents/{path}",
            headers={"Authorization": f"Bearer {token}",
                     "Accept": "application/vnd.github+json"},
            timeout=30)
    if r.status_code == 404:
        return [], None
    r.raise_for_status()
    payload = r.json()
    entries = json.loads(
        base64.b64decode(payload["content"]).decode("utf-8"))
    return entries, payload["sha"]


def _write_file(token, repo, path, entries, sha, message, put=None):
    put = put or requests.put
    body = {
        "message": message,
        "content": base64.b64encode(
            json.dumps(entries, indent=1, ensure_ascii=False)
            .encode("utf-8")).decode("ascii"),
    }
    if sha:
        body["sha"] = sha
    r = put(f"https://api.github.com/repos/{repo}/contents/{path}",
            headers={"Authorization": f"Bearer {token}",
                     "Accept": "application/vnd.github+json"},
            json=body, timeout=30)
    r.raise_for_status()


def save_pending(token, industry, expansions, status,
                 repo=DATA_REPO, get=None, put=None):
    """Append a save to pending.json. Returns 'saved', 'duplicate',
    or 'blocked'."""
    if is_blocked(industry):
        return "blocked"
    published = load_published(repo=repo, get=get)
    pending, sha = _read_file(token, repo, PENDING, get=get)
    if normalize(industry) in known_industries(published, pending):
        return "duplicate"
    pending.append({
        "industry": industry,
        "origin": "Visitor save, pending review",
        "status": status,
        "expansions": expansions,
    })
    _write_file(token, repo, PENDING, pending, sha,
                f"Gallery save (pending): {industry}", put=put)
    return "saved"
