"""One-command run on macOS or Linux with an isolated Neo4j instance."""
import argparse
from getpass import getpass
import os

from openai import APIError, AuthenticationError
from .db import DATABASE, statements
from zipfile import ZipFile, ZIP_DEFLATED
from .server import ephemeral
from .verify import verify


def read_key():
    while True:
        key = getpass("OpenAI API anahtarını yapıştır (gizli, boş Enter ile çık): ").strip()
        if not key:
            raise SystemExit(0)
        if key.isascii() and key.isprintable() and " " not in key and key.startswith("sk-") and "..." not in key and "*" not in key:
            os.environ["OPENAI_API_KEY"] = key
            return
        print("Tam anahtarı sk- ile başlayacak şekilde, tırnak ve boşluk olmadan yapıştır.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("check", "chat", "evaluate", "build"), default="chat", nargs="?")
    args = parser.parse_args()
    if DATABASE != "neo4j":
        raise SystemExit("Unset NEO4J_DATABASE for this isolated demo. For another server use src.chatbot.")
    if args.action in ("chat", "evaluate") and not os.getenv("OPENAI_API_KEY"):
        read_key()
    with ephemeral() as driver:
        if args.action == "build":
            from .pipeline import run
            print(run(driver)["export"])
        else:
            with driver.session(database=DATABASE) as s:
                s.run(statements("export")[0]).consume()
                for stmt in statements("indexes"):
                    s.run(stmt).consume()
                s.run("CALL db.awaitIndexes(300)").consume()
        verify(driver, save=False)
        if args.action == "chat":
            from .chatbot import Chatbot
            bot = Chatbot(driver)
            while True:
                try:
                    question = input("Sorunu Türkçe, İngilizce veya Fransızca yaz (çıkmak için boş Enter)> ").strip()
                except EOFError:
                    break
                if not question:
                    break
                while True:
                    try:
                        result = bot.ask(question, language=os.getenv("ANSWER_LANG", "tr"))
                        break
                    except AuthenticationError as exc:
                        if exc.code == "invalid_api_key":
                            print("OpenAI bu anahtarı geçersiz buldu. Tam anahtarı kopyala veya yeni bir anahtar oluştur.")
                        else:
                            print("OpenAI kimlik doğrulaması başarısız (401). Anahtarı ve proje erişimini kontrol et.")
                        print("Yeni bir anahtar girersen aynı soru tekrar gönderilecek.")
                        read_key()
                        bot = Chatbot(driver)
                print(result["answer"])
                print(result["cypher"], "\n")
        if args.action == "evaluate":
            from .evaluate import new_run
            folder = new_run(driver)
            from .submit import scan
            scan(folder)
            archive = folder.parent / f"INF528_GPT_{folder.name}.zip"
            with ZipFile(archive, "x", compression=ZIP_DEFLATED) as z:
                for name in ("run.json", "full.json", "pruned.json", "summary.json", "evaluation.md"):
                    z.write(folder / name, folder.name + "/" + name)
            print(f"Results for review: {archive}")
            print(f"Run saved. Review without further API calls:\nbash run.command review runs/{folder.name}")


if __name__ == "__main__":
    try:
        main()
    except APIError as exc:
        raise SystemExit(f"OpenAI request failed ({type(exc).__name__}). Check key, billing, network and model access. "
                         "No secret is printed. Any completed questions remain in runs/.") from None
