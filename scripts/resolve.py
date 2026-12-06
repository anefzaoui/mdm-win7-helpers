#!/usr/bin/env python3
"""Decide whether yt-dlp's latest stable release needs a build.

Looks up yt-dlp's latest stable release (yt-dlp/yt-dlp) and keeps it if this
repository has no release for it yet (or always, with --force). Writes `matrix`
(a JSON list, empty or with one build) and `any` (true/false) to
$GITHUB_OUTPUT, and prints them. Stable only: Mister Download Manager installs
yt-dlp's stable releases, on every system, so no nightlies are built.

    python scripts/resolve.py [--force]

Needs `gh` and GH_TOKEN.
"""

import argparse
import json
import os
import re
import subprocess
import sys

VERSION_RE = re.compile(r"^\d{4}\.\d{2}\.\d{2}(\.\d+)?$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def gh_api(path):
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def release_exists(repo, tag):
    result = subprocess.run(["gh", "release", "view", tag, "-R", repo], capture_output=True, text=True)
    return result.returncode == 0


def tag_commit(repo, tag):
    obj = gh_api(f"repos/{repo}/git/ref/tags/{tag}")["object"]
    while obj["type"] == "tag":  # annotated tag: follow it to the commit
        obj = gh_api(f"repos/{repo}/git/tags/{obj['sha']}")["object"]
    return obj["sha"]


def stable():
    tag = gh_api("repos/yt-dlp/yt-dlp/releases/latest")["tag_name"]
    return {
        "channel": "stable",
        "version": tag,
        "commit": tag_commit("yt-dlp/yt-dlp", tag),
        "origin": "yt-dlp/yt-dlp",
        "tag": f"yt-dlp-{tag}",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "anefzaoui/mdm-win7-helpers"))
    args = parser.parse_args()

    builds = []
    build = stable()
    if not VERSION_RE.match(build["version"]) or not SHA_RE.match(build["commit"]):
        sys.exit(f"unexpected upstream data: {build}")
    if release_exists(args.repo, build["tag"]) and not args.force:
        print(f"stable {build['version']}: already released here, skipping")
    else:
        print(f"stable {build['version']} ({build['commit']}): to build")
        builds.append(build)

    matrix = json.dumps(builds)
    print(f"matrix={matrix}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"matrix={matrix}\n")
            f.write(f"any={'true' if builds else 'false'}\n")


if __name__ == "__main__":
    main()
