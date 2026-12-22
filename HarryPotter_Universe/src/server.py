"""Optional disposable Neo4j Community on macOS/Linux. No model is downloaded."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from urllib.request import urlopen

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable

NAME = "neo4j-community-5.26.0"
URL = f"https://dist.neo4j.org/{NAME}-unix.tar.gz"
DIGEST = "ad8ac3398606145502b8f489530bbd39333707ae4668156af16b6086b5b037d7"


def java_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith(("OPENAI_", "NEO4J_"))}
    if sys.platform == "darwin" and not env.get("JAVA_HOME"):
        for v in ("21", "17"):
            res = subprocess.run(["/usr/libexec/java_home", "-F", "-v", v], capture_output=True, text=True)
            if res.returncode == 0:
                env["JAVA_HOME"] = res.stdout.strip()
                break
    java = str(Path(env["JAVA_HOME"]) / "bin/java") if env.get("JAVA_HOME") else shutil.which("java")
    if java:
        out = subprocess.run([java, "-version"], env=env, capture_output=True, text=True)
        if re.search(r'version "(17|21)[."]', out.stderr + out.stdout):
            return env
    raise SystemExit("Install JDK 21 or 17 and set JAVA_HOME, or use an existing Neo4j server (see README).")


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def archive():
    cache = Path(os.environ.get("INF528_CACHE", Path.home() / ".cache" / "inf528"))
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{NAME}.tar.gz"
    if target.is_file() and digest(target) == DIGEST:
        return target
    print("Downloading Neo4j Community 5.26.0 once ...", flush=True)
    with NamedTemporaryFile(dir=cache, delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            with urlopen(URL, timeout=180) as response:
                shutil.copyfileobj(response, tmp)
            tmp.flush()
            if digest(temp) != DIGEST:
                raise ValueError("Neo4j download checksum failed")
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    return target


@contextmanager
def ephemeral():
    env = java_env()
    with TemporaryDirectory(prefix="inf528-") as folder:
        with tarfile.open(archive()) as file:
            file.extractall(folder, filter="data")
        home = Path(folder) / NAME
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        conf = home / "conf/neo4j.conf"
        text = conf.read_text().replace("server.http.enabled=true", "server.http.enabled=false")
        conf.write_text(text + f"""
server.default_listen_address=127.0.0.1
server.bolt.listen_address=127.0.0.1:{port}
server.bolt.advertised_address=127.0.0.1:{port}
server.memory.heap.initial_size=256m
server.memory.heap.max_size=512m
server.memory.pagecache.size=96m
dbms.usage_report.enabled=false
""")
        password = secrets.token_hex(24)
        init = subprocess.run([home / "bin/neo4j-admin", "dbms", "set-initial-password", password],
                              env=env, capture_output=True)
        if init.returncode:
            raise RuntimeError("Could not initialize the temporary Neo4j server.")
        command = home / "bin/neo4j"
        uri = f"bolt://127.0.0.1:{port}"
        print("Starting an isolated Neo4j graph ...", flush=True)
        try:
            subprocess.run([command, "start"], env=env, check=True, stdout=subprocess.DEVNULL)
            with GraphDatabase.driver(uri, auth=("neo4j", password), connection_timeout=2,
                                      notifications_min_severity="OFF") as driver:
                for _ in range(90):
                    try:
                        driver.verify_connectivity()
                        break
                    except ServiceUnavailable:
                        time.sleep(1)
                else:
                    raise RuntimeError("Neo4j did not start within 90 seconds.")
                yield driver
        finally:
            subprocess.run([command, "stop"], env=env, stdout=subprocess.DEVNULL, check=False)
