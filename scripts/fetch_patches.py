#!/usr/bin/env python3
"""Download adang1345/PythonWin7's patches at the pinned commit and check their SHA-256.

    python scripts/fetch_patches.py <pins/build-inputs.json> <output dir>

Fails on any mismatch; writes the patches in the order they must be applied, and
`order.txt` listing them.
"""

import hashlib
import json
import pathlib
import sys
import urllib.request


def main():
    pins = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["pythonwin7"]
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    order = []
    for patch in pins["patches"]:
        url = f"https://raw.githubusercontent.com/{pins['repo']}/{pins['commit']}/patches/{patch['name']}"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != patch["sha256"]:
            sys.exit(f"{patch['name']}: SHA-256 {digest}, expected {patch['sha256']}")
        (out / patch["name"]).write_bytes(data)
        order.append(patch["name"])
        print(f"{patch['name']}: OK {digest}")
    (out / "order.txt").write_text("\n".join(order) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
