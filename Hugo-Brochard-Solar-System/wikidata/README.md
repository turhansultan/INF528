# INF 528 · Wikidata enrichment

Run the commands below from the chatbot folder with the project's existing Python environment.

## Scope and matching

The table entity_links.csv comes from the project's Wikidata identification export. It covers the Sun, the eight planets, five dwarf planets and Europa. These 15 selected entities represent a subset of 70 domain nodes. Each match uses the exact SolarFinal name and an additional type label. The English Wikidata descriptions distinguish Mercury the planet from the chemical element and Europa the Galilean moon from other namesakes. Matching accepts only one node of the intended type and checks any existing QID for conflicts.

## Fetch and inspect

The included preview is the frozen project snapshot. Use --apply directly after the staged build to import it. Run a new fetch in a separate copy to preserve the original measurements.

    ~/.venvs/inf528-solar/bin/python ../wikidata/enrich.py

The default command calls the Wikidata Query Service with fetch.rq. It does not access Neo4j. It saves the original response, processed records, processing timestamp and query checksum to wikidata_preview.json. Inspect this file before import. A successful preview requires at least two distinct Wikidata property IDs per object and at least one external link overall. The mapping QID and local metadata do not count towards this threshold. Several values of one property count once.

If the endpoint is unavailable from Python, paste fetch.rq into https://query.wikidata.org/ and run it. Save the JSON export as external.json inside this folder, then use the following command.

    ~/.venvs/inf528-solar/bin/python ../wikidata/enrich.py --from-json ../wikidata/external.json

The initial identification export contains only labels and descriptions. This second query retrieves the enrichment facts.

## Data model

| Wikidata property | Solar graph destination |
| --- | --- |
| P18 image | wd_images |
| P373 Commons category | wd_commons_categories |
| P528 catalog code | wd_catalog_codes |
| P646 Freebase ID | wd_freebase_ids |
| P138 named after | WD_NAMED_AFTER |
| P61 discoverer or inventor | WD_DISCOVERED_BY |

The import stores scalar facts as lists on existing nodes to retain multiple values. The fields wikidata_id, wd_url, wd_source and wd_property_ids document their origin. External targets have label SolarWikidataEntity and are keyed by QID. Edges carry source = "wikidata" and pid. External targets remain outside SolarFinal so the original graph checks still count 82 nodes and 353 internal links. The supplied chatbot uses these edges for discovery and namesake questions. Mercury has an anonymous P61 value. The import logs and skips that value rather than inventing a discoverer.

## Apply after review

Use the same Neo4j username as the existing chatbot via the NEO4J_USERNAME environment variable. Enter the database URI and password only when prompted. Do not store secrets in these files.

    ~/.venvs/inf528-solar/bin/python ../wikidata/enrich.py --apply

This command checks the local snapshot and the original graph, then imports the snapshot in one write transaction. Repeating the same snapshot reuses the same targets and links. It does not remove older links if a future snapshot changes. Avoid concurrent imports. After import, run the following separately in Neo4j.

~~~cypher
MATCH (n:SolarFinal)
WHERE n.wd_source = 'wikidata'
RETURN count(n) AS linked, min(size(n.wd_property_ids)) AS minimumProperties
~~~

~~~cypher
MATCH (:SolarFinal)-[r {source:'wikidata'}]->(:SolarWikidataEntity)
RETURN type(r) AS relationship, r.pid AS property, count(r) AS links
~~~
