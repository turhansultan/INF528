"""Run the same 15 tasks in each of three languages and both schema modes."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from getpass import getpass
from threading import Event
from uuid import uuid4
import os
from .chatbot import GPT
from .db import ROOT, statements
from .evaluate import new_run, save, read
from .server import ephemeral
from .verify import verify
from .webui import session

LANGS = ("en", "tr", "fr")


def load_graph(driver):
    with driver.session(database="neo4j") as s:
        for stmt in statements("export")[:1] + statements("indexes") + ["CALL db.awaitIndexes(300)"]:
            s.run(stmt).consume()
    verify(driver, save=False)


def run(driver, key, destination):
    """One sequential paired trial per language. Each trial owns its own client and files."""
    destination.mkdir(parents=True, exist_ok=False)
    stop = Event()

    def trial(lang):
        def progress(folder, mode, row):
            print(lang, row['id'], mode, len(row["calls"]), flush=True)
        try:
            with session(key) as client:
                folder = new_run(driver, destination / lang, GPT(client), progress, stop, language=lang)
                if read(folder / "run.json")["complete"]:
                    return str(folder.relative_to(destination))
        except Exception as exc:
            stop.set()
            print(f"{lang}: {type(exc).__name__}. Mevcut yanıtlar saklandı.", flush=True)
            save(destination / (lang + "-error.json"), {"type": type(exc).__name__,
                                                       "status": getattr(exc, "status_code", None)})
        return None

    with ThreadPoolExecutor(max_workers=3) as pool:
        try:
            folders = dict(zip(LANGS, pool.map(trial, LANGS)))
        except KeyboardInterrupt:
            stop.set()
            raise
    save(destination / "batch.json", {"complete": all(folders.values()), "runs": folders,
                                      "method": "Parallel languages, sequential within each language."})
    return folders


def main(key=None):
    if not key:
        key = os.environ.get("OPENAI_API_KEY") or getpass("90 ücretli yanıt için OpenAI API anahtarı: ").strip()
    if not key:
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = ROOT / "runs" / ("flex-" + stamp + "-" + uuid4().hex[:6])
    with ephemeral() as driver:
        load_graph(driver)
        folders = run(driver, key, dest)
    print("Sonuçlar", dest)
    if not all(folders.values()):
        raise SystemExit("Deney tamamlanamadı. Bağlantıyı, model erişimini ve API anahtarını kontrol et.")


if __name__ == "__main__":
    main()
