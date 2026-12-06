#!/usr/bin/env python3
"""Copy a pip requirements file (hashed, as `uv pip compile` writes it) without one package.

    python scripts/strip_requirement.py <in.txt> <out.txt> <package>

yt-dlp's locked Windows PyInstaller requirements point PyInstaller at yt-dlp's own prebuilt
wheel; we build PyInstaller (and its bootloader) from source instead, and keep the rest of
the lock as it is.
"""

import re
import sys


def main():
    source, dest, package = sys.argv[1], sys.argv[2], sys.argv[3].lower()
    blocks, current = [], []
    for line in open(source, encoding="utf-8").read().splitlines():
        if line and not line[0].isspace() and not line.startswith("#"):
            if current:
                blocks.append(current)
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append(current)

    kept, dropped = [], 0
    for block in blocks:
        name = re.match(r"^([A-Za-z0-9_.\-]+)", block[0])
        if name and name.group(1).lower().replace("_", "-") == package and not block[0].startswith("#"):
            dropped += 1
            continue
        kept.extend(block)
    if dropped != 1:
        sys.exit(f"expected one {package} entry in {source}, found {dropped}")
    open(dest, "w", encoding="utf-8").write("\n".join(kept) + "\n")


if __name__ == "__main__":
    main()
