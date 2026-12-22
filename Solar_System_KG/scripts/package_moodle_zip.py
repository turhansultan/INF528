r"""
Packages D:\INF_528\Final_Project\Solar_System_KG\ into a clean single Moodle ZIP:
  D:\INF_528\Final_Project\INF528_FinalProject_17411007_SeyitBilalCelik.zip

Strictly excludes .env, .venv, caches, and local PDF generator scripts, and asserts
zero secret leaks before writing the archive.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUT_ZIP = PROJECT_DIR.parent / "INF528_FinalProject_17411007_SeyitBilalCelik.zip"

SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", ".ipynb_checkpoints"}
SKIP_FILES = {".env", "generate_report.py", "generate_presentation.py"}


def main() -> Path:
    files = sorted(
        p
        for p in PROJECT_DIR.rglob("*")
        if p.is_file()
        and not any(d in p.parts for d in SKIP_DIRS)
        and p.name not in SKIP_FILES
        and p.suffix.lower() != ".zip"
    )

    # Strict secret-leak gate
    env_path = PROJECT_DIR / ".env"
    secrets: list[str] = []
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                if k.strip() in {"NEO4J_PASSWORD", "GEMINI_API_KEY"} and len(v.strip()) >= 5:
                    secrets.append(v.strip())

    for p in files:
        if p.suffix.lower() in {".png", ".pdf"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for s in secrets:
            if s in txt:
                raise RuntimeError(f"ABORTED: Secret value detected in {p}")
        if re.search(r"AIzaSy[0-9A-Za-z_-]{20,}", txt):
            raise RuntimeError(f"ABORTED: Gemini API key pattern detected in {p}")

    # Verify executed notebook has zero error outputs
    nb = json.loads((PROJECT_DIR / "chatbot" / "Solar_System_GraphRAG_Chatbot.ipynb").read_text(encoding="utf-8"))
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    err_cells = [i for i, c in enumerate(code_cells) if any(o.get("output_type") == "error" for o in c.get("outputs", []))]
    if err_cells:
        raise RuntimeError(f"ABORTED: Notebook has error outputs in code cells {err_cells}")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            arcname = str(Path("Solar_System_KG") / p.relative_to(PROJECT_DIR)).replace("\\", "/")
            zf.write(p, arcname)

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"Created clean Moodle ZIP ({len(files)} files, {size_mb:.2f} MB, 0 secret leaks, 0 notebook errors): {OUT_ZIP}")
    return OUT_ZIP


if __name__ == "__main__":
    main()
