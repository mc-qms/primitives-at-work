import streamlit as st

st.set_page_config(page_title="Primitives at Work", page_icon="🧩",
                   layout="centered")

from primitives.core import DEFAULT_MODEL, expand_industry
from primitives.exhibits import EXHIBITS
from primitives.gallery import load_published, save_pending
from primitives.gallery_seed import SEED
from primitives.registry import REGISTRY, NOTES

st.title("Primitives at Work")
st.markdown(
    "Thirty-three small concepts for governing AI agents, written once "
    "in a [public registry](https://github.com/mc-qms/"
    "qms-agent-governance) - deliberately compressed, because the idea "
    "was always that an AI expands them back into full working rules. "
    "The catch: expanding them yourself means copying the concepts "
    "into a chat window and doing homework, and nobody's attention "
    "span survives homework.\n\n"
    "Pick an industry and watch the same 33 concepts put on its "
    "clothes. The concepts don't change. The dialect does."
)

LIVE_CAP = 5  # live expansions per session; the exhibits are the show


def render(expansions):
    for cat, prims in REGISTRY:
        st.subheader(cat)
        for name, _ in prims:
            st.markdown(f"**{name}**")
            note = NOTES.get(name)
            if note:
                st.caption(f"Registry note: {note}")
            st.markdown(expansions[name])


def secret(name):
    try:
        return st.secrets.get(name)
    except Exception:
        return None


# --- Exhibits -------------------------------------------------------

st.subheader("Pre-made expansions")
st.markdown("Three industries, expanded and checked by hand. No model "
            "was run to show you these.")

cols = st.columns(len(EXHIBITS))
open_exhibit = st.session_state.get("exhibit")
for col, industry in zip(cols, EXHIBITS):
    with col:
        kind = "primary" if open_exhibit == industry else "secondary"
        if st.button(industry, key=f"ex-{industry}", type=kind,
                     use_container_width=True):
            st.session_state["exhibit"] = (
                None if open_exhibit == industry else industry)
            st.rerun()

if open_exhibit in EXHIBITS:
    render(EXHIBITS[open_exhibit])

st.divider()

# --- Live mode ------------------------------------------------------

st.subheader("Your industry")
st.markdown("Type an industry and the pipeline expands the registry "
            "into it live: one expansion call, a fidelity audit against "
            "the registry notes, and one bounded repair if the audit "
            "finds drift.")

api_key = secret("OPENROUTER_API_KEY")
expand_prompt = secret("EXPAND_INSTRUCTIONS")
audit_prompt = secret("AUDIT_INSTRUCTIONS")
model = secret("MODEL") or DEFAULT_MODEL

industry = st.text_input("Industry", key="industry",
                         placeholder="e.g. commercial bakeries, "
                                     "dentistry, craft breweries")
used = st.session_state.get("live_used", 0)

if st.button("Expand the primitives", type="primary"):
    if not api_key or not expand_prompt:
        st.info("Live expansion isn't switched on in this deployment "
                "yet. The pre-made expansions above are the "
                "demonstration.")
    elif not industry or not industry.strip():
        st.warning("Name an industry first.")
    elif used >= LIVE_CAP:
        st.warning("That's the live allowance for this session - the "
                   "pre-made expansions above still work.")
    else:
        st.session_state["live_used"] = used + 1
        with st.spinner(f"Expanding into {industry.strip()}..."):
            expansions, status = expand_industry(
                industry.strip(), api_key, expand_prompt, audit_prompt,
                model=model)
        if expansions is None:
            st.session_state.pop("last_live", None)
            st.error("The expansion didn't come back in a form the "
                     "page can verify, so nothing is shown. Try again.")
        else:
            st.session_state["last_live"] = (
                industry.strip(), expansions, status)

last_live = st.session_state.get("last_live")
if last_live:
    live_industry, live_expansions, live_status = last_live
    if live_status == "repaired":
        st.caption("The fidelity audit flagged drift in at least "
                   "one expansion; those were re-expanded before "
                   "display.")
    elif live_status == "unrepaired":
        st.caption("The fidelity audit flagged drift and the "
                   "bounded repair did not verify, so the original "
                   "expansions are shown as-is.")
    render(live_expansions)

    gallery_token = secret("GALLERY_TOKEN")
    if gallery_token and live_status in ("clean", "repaired"):
        if st.button(f"Save {live_industry} to the gallery",
                     key="save-gallery"):
            try:
                outcome = save_pending(gallery_token, live_industry,
                                       live_expansions, live_status)
            except Exception:
                outcome = "error"
            if outcome == "saved":
                st.success("Saved. It joins the shelf below after a "
                           "quick review by the author.")
            elif outcome == "duplicate":
                st.info("That industry is already on the shelf or "
                        "waiting for review.")
            elif outcome == "blocked":
                st.info("That industry can't be saved to the "
                        "gallery.")
            else:
                st.error("The save didn't go through. The expansion "
                         "above is unaffected.")

st.divider()

# --- Gallery --------------------------------------------------------

st.subheader("The gallery")
st.markdown("Expansions saved from live runs, kept for the next "
            "visitor. A save joins the shelf only after it passes "
            "the fidelity audit and a quick review by the author.")


@st.cache_data(ttl=120, show_spinner=False)
def published_entries():
    return load_published()


gallery_entries = SEED + published_entries()
open_gallery = st.session_state.get("gallery_pick")
for i in range(0, len(gallery_entries), 3):
    row = gallery_entries[i:i + 3]
    for col, entry in zip(st.columns(3), row):
        with col:
            name = entry["industry"]
            kind = ("primary" if open_gallery == name
                    else "secondary")
            if st.button(name, key=f"gal-{name}", type=kind,
                         use_container_width=True):
                st.session_state["gallery_pick"] = (
                    None if open_gallery == name else name)
                st.rerun()

if open_gallery:
    for entry in gallery_entries:
        if entry["industry"] == open_gallery:
            st.caption(entry.get("origin", ""))
            render(entry["expansions"])
            break

st.divider()
st.caption(
    "The registry is the product on display; the operative instruction "
    "texts of the author's working agents are not in this app or its "
    "repo - deliberately. The concepts are free. The design is the job."
)
