"""Check local files for credentials before sharing."""
import os
import re


def scan(project):
    for file in project.rglob("*"):
        if file.is_symlink():
            raise ValueError(f"Unexpected symlink {file.name}")
        if not file.is_file():
            continue
        if file.name.startswith(".env") or file.suffix in {".pem", ".key", ".p12"}:
            raise ValueError(f"Unexpected sensitive file {file.name}")
        content = file.read_bytes()
        if re.search(rb"(?<![a-zA-Z0-9])(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,})", content):
            raise ValueError(f"Possible credential in {file.name}")
        for key in ("OPENAI_API_KEY", "NEO4J_PASSWORD", "GH_TOKEN", "GITHUB_TOKEN"):
            value = os.getenv(key)
            if value and len(value) >= 10 and value.encode() in content:
                raise ValueError(f"Potential secret in {file.name}")
