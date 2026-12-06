# yt-dlp for Windows 7 (mdm-win7-helpers)

[![Latest release](https://img.shields.io/github/v/release/anefzaoui/mdm-win7-helpers?label=yt-dlp%20for%20Windows%207)](https://github.com/anefzaoui/mdm-win7-helpers/releases/latest)
[![Nightly](https://img.shields.io/github/v/release/anefzaoui/mdm-win7-helpers?include_prereleases&label=nightly)](https://github.com/anefzaoui/mdm-win7-helpers/releases)
[![Downloads](https://img.shields.io/github/downloads/anefzaoui/mdm-win7-helpers/total)](https://github.com/anefzaoui/mdm-win7-helpers/releases)
[![Build](https://github.com/anefzaoui/mdm-win7-helpers/actions/workflows/build.yml/badge.svg)](https://github.com/anefzaoui/mdm-win7-helpers/actions/workflows/build.yml)

**Current yt-dlp that runs on Windows 7 SP1, 64-bit and 32-bit.** Unofficial builds of
[yt-dlp](https://github.com/yt-dlp/yt-dlp) and a JavaScript runtime for YouTube
([QuickJS-NG](https://github.com/quickjs-ng/quickjs)), built from source in GitHub Actions every
night, following upstream yt-dlp: stable and nightly, each with SHA-256 checksums and a build
provenance attestation.

These are **not** made or supported by the yt-dlp project. yt-dlp's official Windows builds need
Windows 10 or later, because current Python no longer runs on Windows 7; this repository builds
Python itself with the public Windows 7 patches from
[adang1345/PythonWin7](https://github.com/adang1345/PythonWin7), and yt-dlp on top of it.
If you are on Windows 10 or 11, use [yt-dlp's official releases](https://github.com/yt-dlp/yt-dlp/releases).

[Mister Download Manager](https://github.com/anefzaoui/misterdownloadmanager), a free and
open-source download manager for Windows, Linux, macOS and Android, downloads these for its
Windows 7 copy; you can also use them on their own, from the command line.

## Tested on Windows 7

What has been run so far, on Windows 7 SP1 in virtual machines (updated as more is tested):

| | 64-bit | 32-bit |
|---|---|---|
| `qjs.exe` (QuickJS-NG) | runs | runs |
| `yt-dlp.exe --version` | runs, with SP1 + the SHA-2 updates (KB4490628, KB4474419) | fails on a bare SP1 ("procedure not found" loading Python): needs KB2533623; retest pending |
| A YouTube download (`--js-runtimes quickjs:...`) | works | not tested yet |

## Downloads

[Releases](https://github.com/anefzaoui/mdm-win7-helpers/releases): one per upstream yt-dlp
version, stable (`yt-dlp-<version>`) and nightly (`yt-dlp-nightly-<version>`, pre-releases;
the last 7 are kept).

| File | What |
|---|---|
| `yt-dlp.exe` | yt-dlp, 64-bit |
| `yt-dlp_x86.exe` | yt-dlp, 32-bit |
| `qjs.exe`, `qjs_x86.exe` | QuickJS-NG, the JavaScript runtime yt-dlp needs for YouTube |
| `SHA256SUMS.txt` | SHA-256 of every file in the release |
| `BUILD-INPUTS.json` | the exact inputs: yt-dlp commit, Python tag and commit, the patches and their SHA-256, PyInstaller version and commit, QuickJS-NG commit, the workflow run |

**Windows 7 needs** Service Pack 1 and update **KB2533623** (or KB3063858, which replaces it;
both from Microsoft). The C runtimes are bundled in the exes, so the Visual C++ redistributable
should not be needed (to be confirmed on Windows 7).

**Not signed yet.** Code signing (SignPath) is planned; until then, check the checksums.

## Check a download

Compare the file's SHA-256 with the release's `SHA256SUMS.txt` (also in the release notes):

```bat
:: Windows 7 (cmd)
certutil -hashfile yt-dlp.exe SHA256
```

```powershell
# PowerShell 4 or later
Get-FileHash yt-dlp.exe -Algorithm SHA256
```

```sh
# any system with coreutils, in the folder with the downloads
sha256sum -c SHA256SUMS.txt --ignore-missing
```

Each exe also has a build provenance attestation: `gh attestation verify yt-dlp.exe -R
anefzaoui/mdm-win7-helpers` shows that this repository's workflow built it, from which commit.

## YouTube

YouTube needs a JavaScript runtime. yt-dlp prefers Deno, but Deno and Node.js do not run on
Windows 7; QuickJS-NG does (its build targets Windows 7, `_WIN32_WINNT=0x0601`). yt-dlp supports
it natively (`quickjs`, in its `--js-runtimes` option; see yt-dlp's
[EJS wiki page](https://github.com/yt-dlp/yt-dlp/wiki/EJS)). Pass the full path:

```bat
yt-dlp.exe --js-runtimes "quickjs:C:\path\to\qjs.exe" https://www.youtube.com/watch?v=...
```

yt-dlp's challenge-solver scripts (yt-dlp-ejs) are inside the exe; nothing else is fetched.

## How it is built

[`.github/workflows/build.yml`](.github/workflows/build.yml), nightly and on demand:

1. **What to build.** Looks up yt-dlp's latest stable release and latest nightly
   ([`scripts/resolve.py`](scripts/resolve.py)); a version this repository already released is
   skipped, so a night with nothing new builds nothing.
2. **Python for Windows 7, from source** ([`scripts/build-python.ps1`](scripts/build-python.ps1)),
   x64 and x86, on `windows-2022` (Visual Studio 2022): python/cpython at the pinned tag commit,
   with PythonWin7's patches downloaded from the pinned commit and each checked against its
   SHA-256 ([`scripts/fetch_patches.py`](scripts/fetch_patches.py)); `api-ms-win-core-path-l1-1-0.dll`
   (the PathCch functions Windows 7 lacks) compiled from adang1345/api-ms-win-core-path's source
   instead of downloading its release; Tcl/Tk left out. CPython's other external libraries
   (OpenSSL, libffi, zlib, ...) come from CPython's own `cpython-source-deps`/`cpython-bin-deps`,
   the ones python.org's releases use. The Windows SDK's Universal C Runtime is added app-local.
   Cached until a pin changes.
3. **QuickJS-NG** ([`scripts/build-quickjs.ps1`](scripts/build-quickjs.ps1)): `qjs.exe` with
   MSVC, C runtime linked in; smoke: `--help` and a script run the way yt-dlp runs it.
4. **yt-dlp** ([`scripts/build-ytdlp.ps1`](scripts/build-ytdlp.ps1)): PyInstaller from its
   pinned tag commit with its **bootloader compiled in CI** (the prebuilt ones are deleted first;
   PyInstaller's bootloader targets Windows 7 itself); pip, PyInstaller's dependencies and
   yt-dlp's default dependencies from yt-dlp's own hashed lock files; then yt-dlp's own
   `bundle/pyinstaller.py`. The build is marked as variant `mdm-win7`, so `yt-dlp -U` explains
   where updates come from instead of replacing itself with an official build that would not
   start on Windows 7. A check makes sure the exe carries `api-ms-win-core-path-l1-1-0.dll`,
   `ucrtbase.dll` and `vcruntime140.dll`.
5. **Smoke on the runner** ([`scripts/smoke-ytdlp.ps1`](scripts/smoke-ytdlp.ps1)): `--version`,
   `--help`, finds QuickJS-NG, `-U` points here; plus an informational YouTube run with QuickJS
   (GitHub's runners are often refused by YouTube). This proves the build, **not** Windows 7:
   that is tested on real Windows 7 machines.
6. **Release**: the four exes, `SHA256SUMS.txt`, `BUILD-INPUTS.json`, licences; a provenance
   attestation. Signing with SignPath is a placeholder step (TODO).

All inputs are pinned in [`pins/build-inputs.json`](pins/build-inputs.json); actions are pinned
by commit SHA and kept current by Dependabot.

## Status

- CI: green. First releases on 2026-12-06: yt-dlp 2026.12.06 (stable) and nightly 2026.12.06.003813,
  64-bit and 32-bit.
- Built from source in CI: CPython 3.14.10 with the PythonWin7 patches, `api-ms-win-core-path`,
  PyInstaller 6.22.3's bootloader, QuickJS-NG 0.18.0. No fallback to prebuilt Python installers.
- Smoke on Windows Server 2022: `--version`, `--help`, QuickJS-NG found (`JS runtimes:
  quickjs-ng-0.18.0`), self-update refused with a pointer here. YouTube with QuickJS on the runner
  stops at YouTube's "confirm you're not a bot" check (usual for GitHub's runners), after QuickJS
  is picked as the challenge solver.
- Tested on Windows 7: **not yet**.
- Signing: TODO (SignPath).
- Not in these builds: `curl_cffi` (browser impersonation; its prebuilt libcurl is not known to
  run on Windows 7), Deno/Node (do not run on Windows 7).
- Open: a Windows 7 import-table check in CI (every statically imported function must exist on
  Windows 7 SP1), as Mister Download Manager's own Windows 7 build has.

## Licences

This repository's scripts: [MIT](LICENSE). The release files contain yt-dlp (The Unlicense),
CPython (PSF License), PythonWin7's patches (MIT), `api-ms-win-core-path` (LGPL 2.1, from Wine),
PyInstaller's bootloader (GPL 2.0 or later with the bootloader exception), yt-dlp's Python
dependencies and QuickJS-NG (MIT). Details and texts: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
