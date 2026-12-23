"""INF 528. Fetch by default. Only --apply can write to Neo4j."""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ENDPOINT = "https://query.wikidata.org/sparql"
CACHE = HERE / "wikidata_preview.json"
QUERY = (HERE / "fetch.rq").read_text(encoding="utf-8")
FIELDS = {
    "P18": "wd_images",
    "P373": "wd_commons_categories",
    "P528": "wd_catalog_codes",
    "P646": "wd_freebase_ids",
}
LINKS = {"P138": "WD_NAMED_AFTER", "P61": "WD_DISCOVERED_BY"}
with (HERE / "entity_links.csv").open(encoding="utf-8", newline="") as f:
    ITEMS = {r["qid"]: r for r in csv.DictReader(f)}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fetch():
    req = Request(
        ENDPOINT + "?" + urlencode({"query": QUERY, "format": "json"}),
        headers={
            "Accept": "application/sparql-results+json",
            "User-Agent": "INF528SolarGraph/1.0 (https://github.com/hugobrochardd/solar-system-graphrag)",
        },
    )
    for i in range(3):
        try:
            with urlopen(req, timeout=85) as response:
                return json.load(response)
        except HTTPError as e:
            if e.code not in (429, 502, 503, 504) or i == 2:
                raise
            delay = e.headers.get("Retry-After", "")
            wait = int(delay) if delay.isdigit() else 5 * (2**i)
            if wait > 120:
                raise
            print("Retry in", wait, "s", flush=True)
            time.sleep(wait)
        except (URLError, TimeoutError):
            if i == 2:
                raise
            time.sleep(4 * (2**i))


def target_id(value):
    # Accept entity URIs, Wikidata page URLs and QIDs from flat exports.
    m = re.fullmatch(
        r"(?:(?:https?://(?:www[.])?wikidata[.]org/(?:entity|wiki)/)|wd:)?(Q[1-9][0-9]*)/?",
        value,
    )
    return m.group(1) if m else None


def parse(data, skipped=None):
    if skipped is None:
        skipped = []
    bindings = isinstance(data, dict)
    if bindings:
        data = data["results"]["bindings"]
    grouped = {qid: {} for qid in ITEMS}
    for index, source in enumerate(data, 1):
        if bindings:
            row = {k: v.get("value", "") for k, v in source.items()}
            kind = source.get("value", {}).get("type", "")
        else:
            row = source
            kind = ""
        qid = target_id(row.get("item", "").strip())
        prop = row.get("prop", "").rsplit("/", 1)[-1].removeprefix("wdt:")
        require(
            qid in ITEMS and (prop in FIELDS or prop in LINKS),
            f"Unexpected source or property at row {index}. Use fetch.rq for the export.",
        )
        value = (row.get("value") or "").strip()
        reason = None
        if (
            not value
            or kind == "bnode"
            or value.startswith(
                (
                    "_:",
                    "http://www.wikidata.org/.well-known/",
                    "https://www.wikidata.org/.well-known/",
                )
            )
        ):
            reason = "Empty or unnamed value"
        elif prop in LINKS:
            target = target_id(value)
            if not target or kind not in ("", "uri"):
                reason = "No identifiable Wikidata item"
            else:
                value = target
        if reason:
            skipped.append(
                dict(
                    row=index,
                    name=ITEMS[qid]["name"],
                    qid=qid,
                    pid=prop,
                    value=value,
                    kind=kind,
                    reason=reason,
                )
            )
            print(f"Skipped row {index} | {ITEMS[qid]['name']} {prop} | {reason}")
            continue
        grouped[qid].setdefault(prop, {})[value] = row.get("title") or value
    nodes = []
    edges = []
    for qid, entry in ITEMS.items():
        facts = grouped[qid]
        print(
            f"{entry['name']:10} {qid:6} {len(facts)} properties   {' '.join(sorted(facts))}"
        )
        attrs = {
            "wikidata_id": qid,
            "wd_url": entry["url"],
            "wd_source": "wikidata",
            "wd_property_ids": sorted(facts),
        }
        for prop, values in facts.items():
            if prop in FIELDS:
                attrs[FIELDS[prop]] = sorted(values)
            else:
                for target, title in values.items():
                    edges.append(dict(qid=qid, pid=prop, target=target, title=title))
        nodes.append(
            dict(name=entry["name"], label=entry["label"], qid=qid, attrs=attrs)
        )
    missing = [ITEMS[q]["name"] for q, facts in grouped.items() if len(facts) < 2]
    require(
        not missing,
        "Incomplete coverage (minimum two distinct P IDs). Check " + ", ".join(missing),
    )
    require(edges, "No external relationships found.")
    return nodes, edges


def transaction(tx, nodes, edges):
    check = tx.run(
        """UNWIND $rows AS row
    OPTIONAL MATCH (n:SolarFinal {name:row.name}) WHERE row.label IN labels(n)
    WITH row, collect(n) AS matches
    WHERE size(matches) <> 1 OR any(n IN matches WHERE properties(n).wikidata_id IS NOT NULL AND properties(n).wikidata_id <> row.qid)
    RETURN row.name AS name""",
        rows=nodes,
    ).value()
    require(not check, "Missing, ambiguous or conflicting node(s) " + str(check))
    count = tx.run(
        """UNWIND $rows AS row
    MATCH (n:SolarFinal {name:row.name}) WHERE row.label IN labels(n)
    SET n += row.attrs RETURN count(n) AS total""",
        rows=nodes,
    ).single()["total"]
    require(count == len(nodes), "Node count mismatch")
    for pid, rel in LINKS.items():
        batch = [e for e in edges if e["pid"] == pid]
        if not batch:
            continue
        # Only the two fixed relationship names above enter the query string.
        stmt = """UNWIND $rows AS row
        MATCH (n:SolarFinal {wikidata_id:row.qid})
        MERGE (t:SolarWikidataEntity {wikidata_id:row.target})
        SET t.name=row.title, t.source='wikidata'
        MERGE (n)-[r:RELTYPE {source:'wikidata'}]->(t)
        SET r.pid=row.pid
        RETURN count(r) AS total""".replace("RELTYPE", rel)
        require(
            tx.run(stmt, rows=batch).single()["total"] == len(batch),
            "Edge count mismatch",
        )
    return count, len(edges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--apply", action="store_true", help="Import the previously checked preview"
    )
    modes.add_argument(
        "--from-json", type=Path, help="Process a manual export of fetch.rq"
    )
    args = parser.parse_args()
    require(
        len(ITEMS) == 15 and set(re.findall(r"wd:(Q\d+)", QUERY)) == set(ITEMS),
        "Mapping file and query mismatch.",
    )
    digest = hashlib.sha256(QUERY.encode()).hexdigest()
    if args.apply:
        snapshot = json.loads(CACHE.read_text(encoding="utf-8"))
        require(snapshot["query_sha256"] == digest, "Query changed. Refresh preview.")
        nodes, edges = parse(snapshot["raw"])
        require(
            nodes == snapshot["nodes"] and edges == snapshot["edges"],
            "Preview changed. Refresh preview.",
        )
        sys.path.insert(0, str(HERE.parent / "chatbot"))
        import solar_chat as bot

        try:
            with bot.connect() as driver:
                driver.verify_connectivity()
                bot.check_graph(driver)
                with driver.session(
                    database=os.getenv("NEO4J_DATABASE") or None
                ) as session:
                    print(
                        "Committed | nodes, links",
                        session.execute_write(transaction, nodes, edges),
                    )
                bot.check_graph(driver)
        except bot.AuthError:
            sys.exit("Check your Aura database username and password.")
        except (bot.DriverError, bot.Neo4jError) as e:
            sys.exit("Neo4j error | " + str(getattr(e, "code", type(e).__name__)))
        return
    print("Reading Wikidata. No connection to Neo4j.", flush=True)
    raw = (
        json.loads(args.from_json.read_text(encoding="utf-8-sig"))
        if args.from_json
        else fetch()
    )
    skipped = []
    try:
        nodes, edges = parse(raw, skipped)
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        report = HERE / "wikidata_diagnostic.json"
        report.write_text(
            json.dumps(
                dict(error=str(exc), skipped=skipped, raw=raw),
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        raise ValueError(
            f"{exc} See {report.name}. No new preview was approved."
        ) from exc
    snapshot = dict(
        endpoint=ENDPOINT,
        query_sha256=digest,
        processed_utc=datetime.now(timezone.utc).isoformat(),
        skipped=skipped,
        raw=raw,
        nodes=nodes,
        edges=edges,
    )
    temp = CACHE.with_suffix(".tmp")
    temp.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temp.replace(CACHE)
    print("Skipped rows |", len(skipped))
    print("Preview OK |", len(nodes), "nodes |", len(edges), "links |", CACHE)


if __name__ == "__main__":
    try:
        main()
    except (URLError, TimeoutError) as e:
        sys.exit(f"Network error | {e}. See README.md for manual export.")
    except (ValueError, KeyError, TypeError, AttributeError, OSError, ImportError) as e:
        sys.exit(f"Stopped | {e}")
