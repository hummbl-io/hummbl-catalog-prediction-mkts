# AGENTS.md — hummbl-catalog-prediction-mkts

Fleet conventions apply (`~/.agents/AGENTS.md` + `rules/`). Repo-specific:

- **Claims need sources** — every factual statement about the pillar must cite
  an upstream artifact or URL (`rules/claim-honesty-protocol.md`).
- **No secrets** — never commit `.env*`, tokens, or credential material.
- **Branches** — `<type>/<agent>/<short-desc>`; never commit to `main`.
- **Receipts** — bootstrap and gate evidence land in `_receipts/`.
- `sources.json` is the content. `docs/catalog.md` is written from it by
  `python catalog.py render`; never edit that page by hand.
- Run `python -m unittest discover -s tests` before a commit.
