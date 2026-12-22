"""Connection helpers. Credentials come from the environment, never from files."""
import os
import re
from pathlib import Path

from neo4j import GraphDatabase

ROOT = Path(__file__).resolve().parents[1]
DATABASE = os.environ.get("NEO4J_DATABASE", "neo4j")


def connect(uri=None, user=None, password=None):
    uri = uri or os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    user = user or os.environ.get("NEO4J_USER", "neo4j")
    password = password if password is not None else os.environ.get("NEO4J_PASSWORD")
    auth = (user, password) if password else None
    driver = GraphDatabase.driver(uri, auth=auth, notifications_min_severity="OFF")
    driver.verify_connectivity()
    return driver


def statements(name):
    """Split a .cypher file into statements (comments removed, split on ';' at line end)."""
    text = (ROOT / "cypher" / f"{name}.cypher").read_text(encoding="utf-8")
    text = "\n".join(line for line in text.splitlines() if not line.strip().startswith("//"))
    return [s.strip() for s in re.split(r";\s*$", text, flags=re.M) if s.strip()]
