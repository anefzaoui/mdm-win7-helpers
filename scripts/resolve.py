#!/usr/bin/env python3
"""Decide which upstream yt-dlp versions need a build.

Looks up yt-dlp's latest stable release (yt-dlp/yt-dlp) and latest nightly
(yt-dlp/yt-dlp-nightly-builds), and keeps the ones this repository has no
release for yet (or all of them with --force). Writes `matrix` (a JSON list)
and `any` (true/false) to $GITHUB_OUTPUT, and prints them.

    python scripts/resolve.py --channels stable,nightly [--force]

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
        "prerelease": False,
    }


def nightly():
    release = gh_api("repos/yt-dlp/yt-dlp-nightly-builds/releases/latest")
    tag = release["tag_name"]
    # The nightly release says which yt-dlp/yt-dlp commit it was made from.
    match = re.search(r"github\.com/yt-dlp/yt-dlp/commit/([0-9a-f]{40})", release.get("body") or "")
    if not match:
        sys.exit(f"nightly {tag}: no 'Generated from' commit in its release notes")
    commit = match.group(1)
    # Make sure that commit is really yt-dlp/yt-dlp's.
    gh_api(f"repos/yt-dlp/yt-dlp/commits/{commit}")
    return {
        "channel": "nightly",
        "version": tag,
        "commit": commit,
        "origin": "yt-dlp/yt-dlp-nightly-builds",
        "tag": f"yt-dlp-nightly-{tag}",
        "prerelease": True,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--channels", default="stable,nightly")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "anefzaoui/mdm-win7-helpers"))
    args = parser.parse_args()

    lookups = {"stable": stable, "nightly": nightly}
    builds = []
    for channel in [c.strip() for c in args.channels.split(",") if c.strip()]:
        if channel not in lookups:
            sys.exit(f"unknown channel {channel!r}")
        build = lookups[channel]()
        if not VERSION_RE.match(build["version"]) or not SHA_RE.match(build["commit"]):
            sys.exit(f"unexpected upstream data: {build}")
        if release_exists(args.repo, build["tag"]) and not args.force:
            print(f"{channel} {build['version']}: already released here, skipping")
            continue
        print(f"{channel} {build['version']} ({build['commit']}): to build")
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
