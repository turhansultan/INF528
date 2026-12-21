"""Executes chatbot/Solar_System_GraphRAG_Chatbot.ipynb end-to-end and saves outputs."""

from pathlib import Path
import nbformat
from nbclient import NotebookClient

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "chatbot" / "Solar_System_GraphRAG_Chatbot.ipynb"


def main() -> None:
    nb = nbformat.read(str(NB_PATH), as_version=4)
    client = NotebookClient(
        nb,
        timeout=240,
        kernel_name="python3",
        resources={"metadata": {"path": str(NB_PATH.parent)}},
    )
    client.execute()
    nbformat.write(nb, str(NB_PATH))
    print(f"Executed and saved notebook outputs: {NB_PATH}")


if __name__ == "__main__":
    main()
