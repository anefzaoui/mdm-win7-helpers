#!/usr/bin/env python3
"""Write a release's BUILD-INPUTS.json, SHA256SUMS.txt and notes.

    python3 scripts/release_files.py <dist dir> <notes.md>

Reads the build from the environment (CHANNEL, VERSION, COMMIT, ORIGIN, TAG) and the pins from
pins/build-inputs.json. SHA256SUMS.txt is in `sha256sum` format and covers every file in the
release, BUILD-INPUTS.json included.
"""

import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

FILES = {
    "yt-dlp.exe": "yt-dlp for 64-bit Windows 7 SP1 and later",
    "yt-dlp_x86.exe": "yt-dlp for 32-bit Windows 7 SP1 and later",
    "qjs.exe": "QuickJS-NG, a JavaScript runtime yt-dlp can use for YouTube (64-bit)",
    "qjs_x86.exe": "QuickJS-NG, a JavaScript runtime yt-dlp can use for YouTube (32-bit)",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    dist, notes_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    env = os.environ
    pins = json.loads((ROOT / "pins" / "build-inputs.json").read_text(encoding="utf-8"))
    pins.pop("_comment", None)
    run_url = f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"

    missing = [name for name in FILES if not (dist / name).is_file()]
    if missing:
        sys.exit(f"missing from {dist}: {', '.join(missing)}")

    inputs = {
        "yt_dlp": {
            "repo": "yt-dlp/yt-dlp",
            "channel": env["CHANNEL"],
            "version": env["VERSION"],
            "commit": env["COMMIT"],
            "origin": env["ORIGIN"],
        },
        **pins,
        "build": {
            "repository": env["GITHUB_REPOSITORY"],
            "commit": env["GITHUB_SHA"],
            "workflow_run": run_url,
            "runner": "GitHub-hosted windows-2022 (Visual Studio 2022, v143 toolset)",
            "signed": False,
        },
    }
    (dist / "BUILD-INPUTS.json").write_text(json.dumps(inputs, indent=2) + "\n", encoding="utf-8")

    sums = {p.name: sha256(p) for p in sorted(dist.iterdir()) if p.is_file() and p.name != "SHA256SUMS.txt"}
    (dist / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in sums.items()), encoding="utf-8")

    py, pw7, api, pyi, qjs, cimp = (pins[k] for k in ("cpython", "pythonwin7", "api_ms_win_core_path", "pyinstaller", "quickjs_ng", "curl_impersonate"))
    patches = ", ".join(p["name"] for p in pw7["patches"])
    rows = "\n".join(f"| `{n}` | {FILES.get(n, 'build inputs, checksums or licences')} | `{h}` |" for n, h in sums.items())
    notes = f"""Unofficial builds for **Mister Download Manager's Windows 7 copy**. Not made or supported by the yt-dlp project.

yt-dlp **{env['VERSION']}** ({env['CHANNEL']}), from [yt-dlp/yt-dlp@{env['COMMIT'][:12]}](https://github.com/yt-dlp/yt-dlp/commit/{env['COMMIT']}), built from source by [this run]({run_url}).

| File | What | SHA-256 |
|---|---|---|
{rows}

**Built from**
- Python {py['tag'].lstrip('v')} from [{py['repo']}@{py['commit'][:12]}](https://github.com/{py['repo']}/commit/{py['commit']}), with [{pw7['repo']}@{pw7['commit'][:12]}](https://github.com/{pw7['repo']}/tree/{pw7['commit']}/patches)'s patches ({patches}), each checked by SHA-256
- `api-ms-win-core-path-l1-1-0.dll` from [{api['repo']}@{api['commit'][:12]}](https://github.com/{api['repo']}/tree/{api['commit']}) (LGPL-2.1, from Wine)
- PyInstaller {pyi['tag'].lstrip('v')} with its bootloader compiled in CI (patched to name the Windows update Python needs when it is missing), from [{pyi['repo']}@{pyi['commit'][:12]}](https://github.com/{pyi['repo']}/tree/{pyi['commit']})
- curl_cffi (browser impersonation) built in CI from its source release, with libcurl-impersonate from [{cimp['repo']} {cimp['tag']}](https://github.com/{cimp['repo']}/releases/tag/{cimp['tag']}) (SHA-256 pinned: x64 `{cimp['libcurl']['x64']['sha256']}`, x86 `{cimp['libcurl']['x86']['sha256']}`)
- QuickJS-NG {qjs['tag'].lstrip('v')} from [{qjs['repo']}@{qjs['commit'][:12]}](https://github.com/{qjs['repo']}/tree/{qjs['commit']})
- yt-dlp's Python dependencies from its own hashed lock files (`bundle/requirements/`)

**Windows 7 needs** SP1 and update **KB3063858** (or KB2533623, which it replaces); without it, yt-dlp says so and gives Microsoft's download link. Nothing else: the C runtimes are inside the exe. Every file the exes carry is checked against a bare Windows 7 SP1's DLLs. These files are **not signed yet**.

**Check a download:** `certutil -hashfile yt-dlp.exe SHA256` (Windows 7), `Get-FileHash yt-dlp.exe` (PowerShell 4+), or `sha256sum -c SHA256SUMS.txt`; compare with the table above. `gh attestation verify yt-dlp.exe -R {env['GITHUB_REPOSITORY']}` checks that this workflow built it.

YouTube: pass `--js-runtimes quickjs:<full path to qjs.exe>`. Browser impersonation (`--impersonate`, and the sites that need it) works: curl_cffi is inside the exes, as in yt-dlp's official Windows builds.
"""
    notes_path.write_text(notes, encoding="utf-8")
    print((dist / "SHA256SUMS.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
