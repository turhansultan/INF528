"""
Fetches the expanded verbatim English Wikipedia reference corpus for the
INF 528 Final Project (The Solar System — 36 domain entities, 59 explicit rels)
via the official MediaWiki API in a single batched request.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_MD = ROOT_DIR / "data" / "source_text.md"
OUT_META = ROOT_DIR / "outputs" / "wikipedia_sources.json"

TITLES = [
    "Solar System",
    "Ceres (dwarf planet)",
    "Galilean moons",
    "Enceladus",
    "Charon (moon)",
    "Apollo 11",
    "Mariner 10",
    "Voyager 1",
    "Voyager 2",
    "Galileo (spacecraft)",
    "Cassini–Huygens",
    "MESSENGER",
    "New Horizons",
    "Juno (spacecraft)",
]

EXPECTED_ENTITIES = [
    "Sun",
    "Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune",
    "Ceres", "Pluto",
    "Moon", "Phobos", "Deimos", "Io", "Europa", "Ganymede", "Callisto",
    "Titan", "Enceladus", "Rhea", "Triton", "Charon",
    "Inner Solar System", "Asteroid Belt", "Outer Solar System", "Kuiper Belt",
    "Apollo 11", "Mariner 10", "Voyager 1", "Voyager 2", "Galileo",
    "Cassini", "MESSENGER", "New Horizons", "Juno",
]


def fetch_batch(titles: list[str], intro_only: bool = False) -> dict:
    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts|revisions",
        "explaintext": "1",
        "exsectionformat": "plain",
        "exlimit": "20",
        "rvprop": "ids|timestamp",
        "redirects": "1",
        "titles": "|".join(titles),
    }
    if intro_only:
        params["exintro"] = "1"
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "INF528-GSU-SolarSystemKG-FinalProject/1.0 (Academic coursework)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def trim_lead(text: str, max_words: int = 240) -> str:
    paras = [p.strip() for p in re.split(r"\n{2,}", text.strip()) if p.strip()]
    selected: list[str] = []
    wc = 0
    for p in paras:
        if len(p) < 60 and not p.endswith("."):
            continue
        words = p.split()
        if selected and wc + len(words) > max_words:
            break
        selected.append(p)
        wc += len(words)
        if wc >= max_words - 40:
            break
    return "\n\n".join(selected)


def trim_main_solar_system(text: str, max_words: int = 2400) -> str:
    paras = [p.strip() for p in re.split(r"\n{2,}", text.strip()) if p.strip()]
    selected: list[str] = []
    wc = 0
    for p in paras:
        if p in {"See also", "Notes", "References", "Further reading", "External links"}:
            break
        words = p.split()
        if wc + len(words) > max_words and selected:
            break
        selected.append(p)
        wc += len(words)
    return "\n\n".join(selected)


def main() -> None:
    raw_main = fetch_batch([TITLES[0]], intro_only=False)
    raw_sec = fetch_batch(TITLES[1:], intro_only=True)
    pages_by_title: dict[str, dict] = {}
    for raw in (raw_main, raw_sec):
        for page in raw.get("query", {}).get("pages", {}).values():
            if "missing" not in page:
                pages_by_title[page["title"]] = page

    retrieved_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    md_parts = [
        "# Expanded Reference Source Text: The Solar System (*Le Système Solaire*)",
        "",
        f"**Retrieved:** {retrieved_utc} via official English Wikipedia MediaWiki API (verbatim text, CC BY-SA 4.0)  ",
        "**Author:** Seyit Bilal Çelik (17411007) — INF 528 Final Project",
        "",
        "---",
        "",
    ]
    meta_records = []

    for title in TITLES:
        # Match direct or normalized title
        page = pages_by_title.get(title) or pages_by_title.get(title.replace("–", "-"))
        if not page:
            # Fuzzy fallback by prefix
            for k, v in pages_by_title.items():
                if k.lower().startswith(title.split("(")[0].strip().lower()):
                    page = v
                    break
        if not page:
            raise RuntimeError(f"Missing Wikipedia page for: {title}")

        rev = (page.get("revisions") or [{}])[0]
        full_extract = page.get("extract", "")
        excerpt = (
            trim_main_solar_system(full_extract, max_words=5500)
            if page["title"] == "Solar System"
            else trim_lead(full_extract, max_words=210)
        )
        wc = len(excerpt.split())
        page_url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(page["title"].replace(" ", "_"))

        md_parts.append(f"## {page['title']}")
        md_parts.append(f"*Source: {page_url} (revid `{rev.get('revid', 'unknown')}`, {wc} words)*")
        md_parts.append("")
        md_parts.append(excerpt)
        md_parts.append("")
        md_parts.append("---")
        md_parts.append("")

        meta_records.append(
            {
                "title": page["title"],
                "url": page_url,
                "revid": rev.get("revid"),
                "timestamp": rev.get("timestamp"),
                "word_count": wc,
            }
        )

    full_md = "\n".join(md_parts)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_META.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(full_md, encoding="utf-8")

    # Verify verbatim entity coverage
    lower_md = full_md.lower()
    missing = [e for e in EXPECTED_ENTITIES if e.lower() not in lower_md]
    total_words = sum(r["word_count"] for r in meta_records)
    summary = {
        "retrieved_utc": retrieved_utc,
        "article_count": len(meta_records),
        "total_words": total_words,
        "expected_entities": len(EXPECTED_ENTITIES),
        "matched_entities": len(EXPECTED_ENTITIES) - len(missing),
        "missing_entities": missing,
        "articles": meta_records,
    }
    OUT_META.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved {OUT_MD} ({total_words} words across {len(meta_records)} articles)")
    print(f"Entity coverage: {summary['matched_entities']}/{summary['expected_entities']} | Missing: {missing}")


if __name__ == "__main__":
    main()
