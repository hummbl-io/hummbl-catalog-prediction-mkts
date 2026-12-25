"""Check and print this catalog of data sources. Standard library only.

  python catalog.py validate   check sources.json (no network)
  python catalog.py render     rewrite docs/catalog.md from sources.json
  python catalog.py check      open every address and record what came back
"""

from __future__ import annotations

import concurrent.futures
import datetime
import http.client
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources.json"
PAGE = ROOT / "docs" / "catalog.md"
ROLES = {
    "authority": "publishes the original record",
    "aggregator": "collects records from others",
}
FIELDS = {"id", "name", "operator", "role", "holds", "docs", "open_url", "checked"}
USER_AGENT = "Mozilla/5.0 (compatible; catalog-check/0.1)"


def load(path: Path = SOURCES) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _is_https(url: object) -> bool:
    if not isinstance(url, str) or any(c.isspace() or not c.isprintable() for c in url):
        return False
    try:
        parts = urlsplit(url)
        parts.port  # noqa: B018  a bad port raises here
    except ValueError:
        return False
    return parts.scheme == "https" and bool(parts.hostname) and "@" not in parts.netloc


def _breaks(text: str) -> bool:
    """A line break anywhere, also at the very end, would split a row of the page."""
    return text.splitlines(keepends=True) != text.splitlines()


def _is_result(code: object) -> bool:
    """An HTTP status, or 0 for an address that could not be reached."""
    return isinstance(code, int) and not isinstance(code, bool) and (code == 0 or 100 <= code <= 599)


def _is_date(text: object) -> bool:
    """A real date written as YYYY-MM-DD. Python also reads forms like 20261225, which the page would show as is."""
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def problems(catalog: object, results: bool = True) -> list[str]:
    """Everything wrong with the catalog, in plain words. Empty means it is fine.

    With `results=False`, past check results are not looked at and may be missing.
    """
    if not isinstance(catalog, dict):
        return ["the catalog is not an object"]
    found = []
    ids = set()
    if set(catalog) != {"title", "sources"}:
        wrong = sorted(set(catalog) ^ {"title", "sources"})
        found.append(f"catalog: missing or unknown root fields {wrong}")
    if not isinstance(catalog.get("title"), str) or not catalog["title"].strip():
        found.append("catalog: title is empty")
    elif _breaks(catalog["title"]):
        found.append("catalog: title has a line break")
    if not isinstance(catalog.get("sources"), list) or not catalog["sources"]:
        return found + ["the catalog has no sources"]
    for number, source in enumerate(catalog["sources"], 1):
        if not isinstance(source, dict):
            found.append(f"source {number}: not an object")
            continue
        raw_id = source.get("id")
        label = raw_id if isinstance(raw_id, str) and raw_id.strip() else f"source {number}"
        wrong = set(source) ^ FIELDS
        if not results:
            wrong -= {"checked"}
        if wrong:
            wrong = sorted(wrong)
            found.append(f"{label}: missing or unknown fields {wrong}")
            continue
        if not isinstance(raw_id, str) or not raw_id.strip():
            found.append(f"source {number}: id is empty")
        elif raw_id in ids:
            found.append(f"{label}: listed twice")
        else:
            ids.add(raw_id)
            if _breaks(raw_id):
                found.append(f"source {number}: id has a line break")
        for field in ("name", "operator", "holds"):
            if not isinstance(source[field], str) or not source[field].strip():
                found.append(f"{label}: {field} is empty")
            elif _breaks(source[field]):
                found.append(f"{label}: {field} has a line break")
        if not isinstance(source["role"], str) or source["role"] not in ROLES:
            found.append(f"{label}: role must be one of {sorted(ROLES)}")
        if not _is_https(source["docs"]):
            found.append(f"{label}: docs is not an https address")
        if source["open_url"] is not None and not _is_https(source["open_url"]):
            found.append(f"{label}: open_url is not an https address")
        if not results:
            continue
        checked = source["checked"]
        if not isinstance(checked, dict) or set(checked) != {"on", "of", "docs", "open_url"}:
            found.append(f"{label}: checked must have on, of, docs and open_url")
            continue
        if checked["of"] != [source["docs"], source["open_url"]]:
            found.append(f"{label}: an address changed since the last check, run: python catalog.py check")
        if not _is_date(checked["on"]):
            found.append(f"{label}: checked.on is not a date like 2026-12-25")
        if not _is_result(checked["docs"]):
            found.append(f"{label}: checked.docs must be an HTTP status or 0")
        if (source["open_url"] is None) != (checked["open_url"] is None):
            found.append(f"{label}: open_url and its check do not match")
        elif checked["open_url"] is not None and not _is_result(checked["open_url"]):
            found.append(f"{label}: checked.open_url must be an HTTP status or 0")
    return found


def is_open(source: dict) -> bool:
    return source["checked"]["open_url"] == 200


def render(catalog: dict) -> str:
    sources = sorted(catalog["sources"], key=lambda s: s["name"].casefold())
    open_count = sum(is_open(s) for s in sources)
    lines = [
        f"# {catalog['title']}: data sources",
        "",
        "Written by `python catalog.py render` from `sources.json`. Do not edit by hand.",
        "",
        f"{len(sources)} sources. {open_count} answered a request made without an account or key.",
        "",
        "| Source | What it holds | Run by | Role | Works without an account | Checked |",
        "|---|---|---|---|---|---|",
    ]
    for s in sources:
        if s["open_url"] is None:
            access = "Not tested"
        elif is_open(s):
            access = f"[Yes]({s['open_url']})"
        else:
            code = s["checked"]["open_url"]
            access = f"Did not work ({code})" if code else "No answer"
        cells = [
            f"[{s['name']}]({s['docs']})", s["holds"], s["operator"],
            s["role"], access, s["checked"]["on"],
        ]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    lines += [
        "",
        "## What the columns mean",
        "",
        *(f"- **{role}**: {meaning}." for role, meaning in ROLES.items()),
        "- **Works without an account**: one request, with no account or key, was answered on",
        "  the date shown. It does not mean every part of the service is free, and it says",
        "  nothing about reuse rights. Read the source's own terms before using its data.",
        "- **Not tested**: we have no address that reliably answers a program without an account.",
        "",
        "Being listed is not a recommendation, and the order is alphabetical.",
        "",
    ]
    return "\n".join(lines)


def status(url: str | None, timeout: int = 25) -> int | None:
    """The HTTP status for an address: 0 if there was no usable answer, None if there is no address.

    Only the number is kept. Some sources redirect to addresses that carry
    temporary access tokens, and those must never be saved.
    """
    if url is None:
        return None
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            code = response.status
    except urllib.error.HTTPError as error:
        code = error.code
    except (OSError, ValueError, http.client.HTTPException):
        return 0
    return code if _is_result(code) else 0


def check(catalog: dict, today: str, get=status) -> list[str]:
    """Update every source's `checked` field. Returns the ones that did not answer."""
    sources = catalog["sources"]
    addresses = [url for s in sources for url in (s["docs"], s["open_url"])]
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        results = list(pool.map(get, addresses))
    failed = []
    for s, docs, opened in zip(sources, results[::2], results[1::2]):
        s["checked"] = {"on": today, "of": [s["docs"], s["open_url"]], "docs": docs, "open_url": opened}
        if docs != 200:
            failed.append(f"{s['id']}: docs answered {docs}")
        if opened not in (None, 200):
            failed.append(f"{s['id']}: open_url answered {opened}")
    return failed


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in ("validate", "render", "check"):
        print(__doc__)
        return 2
    catalog = load()
    failed = []
    if argv[0] == "check":
        wrong = problems(catalog, results=False)
        if wrong:
            print("\n".join(wrong))
            return 1
        today = datetime.datetime.now(datetime.UTC).date().isoformat()
        failed = check(catalog, today)
    wrong = problems(catalog)
    if wrong:
        print("\n".join(wrong))
        return 1
    if argv[0] == "check":
        text = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
        SOURCES.write_text(text, encoding="utf-8", newline="\n")
    if argv[0] in ("check", "render"):
        PAGE.write_text(render(catalog), encoding="utf-8", newline="\n")
    print("\n".join(failed) or f"{len(catalog['sources'])} sources are fine")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
