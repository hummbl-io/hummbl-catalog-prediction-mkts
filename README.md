# hummbl-catalog-prediction-mkts

A checked list of 13 data sources for prediction markets: markets, forecasts, the US regulator and public figures to compare them with.

**[See the list](docs/catalog.md)**

For each source it says what it holds, who runs it, whether it publishes original records or
collects them from others, and whether it answered a request made without an account. Every
listed address was opened on the date shown. A source with no address to try says "Not tested".

## Use it

Needs Python 3.11 or later, and nothing else.

```sh
python catalog.py validate   # check sources.json, no network needed
python catalog.py check      # open every address again and record what came back
python catalog.py render     # rewrite docs/catalog.md
python -m unittest discover -s tests
```

`check` fails, and names the source, when an address stops working.

## Add a source

Add an entry to `sources.json` without `checked`, then run `python catalog.py check`, which adds it. Use the source's own
documentation page for `docs`. Set `open_url` to an address that works without an account, or
to `null` if there is none.

## Limits

- One answered request does not mean a whole service is free or that its data may be reused.
  Read the source's own terms.
- Being listed is not a recommendation.
- The list is a start, not a complete survey.

## Background

This repository was created on 28 September 2026 as an empty starting point. How it was
admitted, and what may happen to it later, is in [docs/admission.md](docs/admission.md) and
[docs/consolidation-plan.md](docs/consolidation-plan.md).

## License

MIT or Apache 2.0, at your option. Copyright 2026 Reuben Bowlby. See [LICENSE](LICENSE).
