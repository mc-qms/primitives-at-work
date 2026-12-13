# Primitives at Work

Thirty-three small concepts for governing AI agents — the
[Semantic Primitives](https://github.com/mc-qms/qms-agent-governance) —
expanded live into any industry's working dialect.

The registry holds the concepts in compressed form: a name, and where
needed a short disambiguation note. The intended use was always to hand
them to an AI and let it expand them back into full operative rules.
This app does that expansion in front of you: pick a pre-made industry
(biopharma, aerospace, farming) or type your own.

## How it works

- **Exhibits** are fixed text, expanded and checked by hand. No model
  runs to display them.
- **Live mode** is one function: an expansion call renders all 33
  primitives into the requested industry; a code gate verifies the
  response covers every primitive exactly once; a fidelity audit
  compares each expansion against the registry notes; one bounded
  repair re-expands anything the audit flags. Nothing that fails the
  gate is rendered.
- **The gallery** keeps expansions saved from live runs for the next
  visitor. Only a run that passes the fidelity audit can be saved;
  saves wait in a separate data repo until the author publishes them,
  so a save never redeploys the app. The Funeral Homes expansion from
  the first live run is the gallery's first entry.
- The live prompts and the API key live in the deployment's Streamlit
  Secrets, not in this repo — the same pattern as the author's other
  demos. The concepts are public; the operative instruction craft is
  the hireable asset.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Without Secrets, the app runs in exhibits-only mode.
