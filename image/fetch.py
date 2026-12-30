"""Fetch the published files of a CMDOP server into a new folder, for the Dockerfile beside this: fetch.py VERSION FOLDER

VERSION has to be the one that install.cmdop.ai offers now. The document of a version is signed with Ed25519, and only with one of
these keys it counts. Each program has to have the size and the SHA-256 that stand in it. Needs OpenSSL 3.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request

HOME = "https://install.cmdop.ai/releases/server"
KEYS = {"cmdop-release-2026-11": "aa873cc18eaf6a2810ff8d66d07b2a42bb7e06ef0cb2b2a8c0d0ce691cfba738"}
PROCESSORS = {"x86_64": "amd64", "aarch64": "arm64"}
TEXTS = {"NOTICES.txt": "notices_sha256", "TERMS.txt": "terms_sha256"}


def fetch(url):
    # The service in front of the address refuses Python's own name.
    request = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(request, timeout=120) as answer:
        return answer.read()


def verified(text):
    """The signed part, once a known key has signed exactly its bytes."""
    start = text.index('"signed":') + len('"signed":')
    while text[start].isspace():
        start += 1
    signed, end = json.JSONDecoder().raw_decode(text, start)
    document = json.loads(text)
    if document["signed"] != signed:
        raise SystemExit("the document has an unexpected shape")
    for signature in document["signatures"]:
        key = KEYS.get(signature["key_id"])
        if key is None or signature["algorithm"] != "ed25519":
            continue
        with tempfile.TemporaryDirectory() as folder:
            # A raw Ed25519 key in the wrapping that OpenSSL reads.
            parts = {"key": bytes.fromhex("302a300506032b6570032100" + key), "body": text[start:end].encode(), "signature": bytes.fromhex(signature["value"])}
            for name, data in parts.items():
                (Path(folder) / name).write_bytes(data)
            done = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", "key", "-rawin", "-in", "body",
                                   "-sigfile", "signature"], cwd=folder, capture_output=True, check=False)
        if done.returncode == 0:
            return signed
        raise SystemExit("the document's signature is wrong")
    raise SystemExit("the document is not signed with a known key")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def files(version, get=fetch):
    """{name in the folder: bytes}, each compared before it counts."""
    signed = verified(get(f"{HOME}/stable.json").decode())
    if (signed["product"], signed["channel"], signed["version"]) != ("ai.cmdop.server", "stable", version):
        raise SystemExit(f"offered now is {signed['product']} {signed['version']}, not {version}")
    made = {}
    for processor, docker in PROCESSORS.items():
        one = next(a for a in signed["artifacts"] if a["architecture"] == processor and a["component"] == "server")
        data = get(f"{HOME}/v/{version}/{one['file']}")
        if (len(data), sha(data)) != (one["size"], one["sha256"]):
            raise SystemExit(f"{one['file']} is not the file that the document names")
        made[f"{docker}/cmdop-server"] = data
    sums = dict(reversed(line.split("  ", 1)) for line in get(f"{HOME}/v/{version}/SHA256SUMS").decode().splitlines())
    for name, field in TEXTS.items():
        made[name] = get(f"{HOME}/v/{version}/{name}")
        # The signed document names the texts too, from 0.1.82 on.
        if sha(made[name]) != sums.get(name) or sha(made[name]) != signed["server"].get(field, sums.get(name)):
            raise SystemExit(f"{name} is not the file that was published")
    return made


def main():
    version, folder = sys.argv[1], Path(sys.argv[2])
    for name, data in files(version).items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o755 if path.name == "cmdop-server" else 0o644)
        print(f"{sha(data)}  {name}")
    (folder / "own/data").mkdir(parents=True)


if __name__ == "__main__":
    main()
