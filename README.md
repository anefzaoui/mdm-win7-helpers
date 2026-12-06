# yt-dlp for Windows 7 (mdm-win7-helpers)

[![Latest release](https://img.shields.io/github/v/release/anefzaoui/mdm-win7-helpers?label=yt-dlp%20for%20Windows%207)](https://github.com/anefzaoui/mdm-win7-helpers/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/anefzaoui/mdm-win7-helpers/total)](https://github.com/anefzaoui/mdm-win7-helpers/releases)
[![Build](https://github.com/anefzaoui/mdm-win7-helpers/actions/workflows/build.yml/badge.svg)](https://github.com/anefzaoui/mdm-win7-helpers/actions/workflows/build.yml)

**Current yt-dlp that runs on Windows 7 SP1, 64-bit and 32-bit.** Unofficial builds of
[yt-dlp](https://github.com/yt-dlp/yt-dlp) with browser impersonation (curl_cffi), and a
JavaScript runtime for YouTube ([QuickJS-NG](https://github.com/quickjs-ng/quickjs)), built from
source in GitHub Actions for every stable yt-dlp release, each with SHA-256 checksums and a
build provenance attestation.

These are **not** made or supported by the yt-dlp project. yt-dlp's official Windows builds need
Windows 10 or later, because current Python no longer runs on Windows 7; this repository builds
Python itself with the public Windows 7 patches from
[adang1345/PythonWin7](https://github.com/adang1345/PythonWin7), and yt-dlp on top of it.
If you are on Windows 10 or 11, use [yt-dlp's official releases](https://github.com/yt-dlp/yt-dlp/releases).

[Mister Download Manager](https://github.com/anefzaoui/misterdownloadmanager), a free and
open-source download manager for Windows, Linux, macOS and Android, downloads these for its
Windows 7 copy; you can also use them on their own, from the command line.

## What Windows 7 needs

**Service Pack 1 and update KB3063858** (or the older KB2533623, which it replaces), from
Microsoft:

- [KB3063858 for 64-bit Windows 7 SP1](https://download.microsoft.com/download/0/8/E/08E0386B-F6AF-4651-8D1B-C0A95D2731F0/Windows6.1-KB3063858-x64.msu)
- [KB3063858 for 32-bit Windows 7 SP1](https://download.microsoft.com/download/C/9/6/C96CD606-3E05-4E1C-B201-51211AE80B1E/Windows6.1-KB3063858-x86.msu)

(`yt-dlp_x86.exe` on a 64-bit Windows 7 needs the 64-bit update.) A Windows 7 that has the
2019 SHA-2 update **KB4474419** (or a later monthly rollup) already has what KB3063858 adds: its
newer kernel32.dll carries the same functions, and the exes check for the function, not for the
update's name. Install it, restart Windows, and that's all: the C runtimes (the Universal C Runtime, which KB2999226 would install, and the
Visual C++ runtime) are inside the exes, so neither KB2999226 nor a Visual C++ redistributable is
needed.

Why: Python 3.9 and later load their DLLs with `AddDllDirectory`, which Windows 7 SP1 only has
with that update. Without it, these builds stop before Python starts and say so in plain words,
with the link for that computer (exit code 3), instead of the loader's "Failed to load Python
DLL ... The specified procedure could not be found":

```
This program needs a Windows update that this computer does not have yet:
KB3063858 (it replaces KB2533623). Python, which this program is written in, needs it
to start on Windows 7.

Install it from Microsoft, restart Windows, then run this program again:
https://download.microsoft.com/download/C/9/6/C96CD606-3E05-4E1C-B201-51211AE80B1E/Windows6.1-KB3063858-x86.msu
```

On every build, each function each file in the exes imports is looked up in what a bare
Windows 7 SP1 really exports (its DLLs' export tables, x64 and x86, in [`pins/`](pins)):
KB3063858's `AddDllDirectory` and `RemoveDllDirectory` are the only ones it lacks. `qjs.exe`
needs nothing beyond SP1.

## Tested on Windows 7

On Windows 7 SP1 in virtual machines (64-bit en-US and 32-bit fr-FR):

| | 64-bit | 32-bit |
|---|---|---|
| Bare SP1 (no update at all) | yt-dlp: the KB3063858 message, x64 link, exit 3; qjs runs | yt-dlp: the KB3063858 message, x86 link, exit 3; qjs runs |
| `yt-dlp_x86.exe` on 64-bit Windows 7, bare SP1 | | the message with the **x64** link |
| SP1 + **KB3063858 only** (no KB2999226, no VC++ runtime) | | runs: `--version`, Chrome/Firefox/Safari targets, Bandcamp and YouTube downloads |
| SP1 + KB4474419, KB4490628, KB2999226 | runs: `--version`, impersonation targets, Bandcamp and YouTube downloads; `yt-dlp_x86.exe` too | |
| Bandcamp (requires impersonation) | downloads | downloads |
| YouTube (`--js-runtimes quickjs:...`) | downloads | downloads |
| Vimeo `vimeo.com/76979871` | "only works when logged-in", as with official yt-dlp | the same |

The first build (2026.12.06, before curl_cffi and the message) needed the same: on the bare
32-bit SP1 it failed with "procedure not found", and with only KB3063858 added it ran.

## Downloads

[Releases](https://github.com/anefzaoui/mdm-win7-helpers/releases): one per stable yt-dlp
version (`yt-dlp-<version>`). There are no nightly builds: Mister Download Manager installs
yt-dlp's stable releases, on every system.

| File | What |
|---|---|
| `yt-dlp.exe` | yt-dlp, 64-bit, with curl_cffi |
| `yt-dlp_x86.exe` | yt-dlp, 32-bit, with curl_cffi |
| `qjs.exe`, `qjs_x86.exe` | QuickJS-NG, the JavaScript runtime yt-dlp needs for YouTube |
| `SHA256SUMS.txt` | SHA-256 of every file in the release |
| `BUILD-INPUTS.json` | the exact inputs: yt-dlp commit, Python tag and commit, the patches and their SHA-256, PyInstaller version and commit, curl-impersonate's version and SHA-256, QuickJS-NG commit, the workflow run |
| `*LICENSES*.txt`, `THIRD_PARTY_NOTICES.md` | the licences of everything inside |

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

## Browser impersonation

Some sites answer only clients that look like a browser (Bandcamp, for one; more of yt-dlp's
extractors ask for it). yt-dlp does that with [curl_cffi](https://github.com/lexiforest/curl_cffi),
which wraps [curl-impersonate](https://github.com/lexiforest/curl-impersonate): curl built with
BoringSSL, so its TLS and HTTP/2 look like Chrome's, Safari's or Firefox's. Both exes carry it,
as yt-dlp's official Windows builds do: `yt-dlp.exe --list-impersonate-targets` lists the
targets, and `--impersonate chrome` picks one.

It runs on Windows 7 as it is: curl-impersonate's own Windows build already falls back to
`RtlGenRandom` where Windows 7 has no `ProcessPrng` (the function current BoringSSL asks for),
and its import tables name only functions a bare SP1 has (checked on every build). There is no
official 32-bit Windows wheel of curl_cffi, so both exes get curl_cffi built here from its source
release (the SHA-256 yt-dlp's own lock names) against curl-impersonate's own Windows release
(SHA-256 pinned in [`pins/build-inputs.json`](pins/build-inputs.json)).

## Limits

- **Vimeo, logged out:** `https://vimeo.com/76979871` stops with "The web client only works
  when logged-in" with **official** yt-dlp 2026.12.06 and curl_cffi 0.17.0 too (tested on Ubuntu
  24.04, 2026-12-06), and the same video's player link (`https://player.vimeo.com/video/76979871`)
  lists its formats but every one is DRM-protected, there and here alike. Other Vimeo videos
  tried the same day with official yt-dlp asked for a login, a password, the embedding page, or
  got a 403 with Chrome impersonation. That is Vimeo and yt-dlp today, not these builds: pass
  cookies or an account, as yt-dlp's message says.
- No Deno or Node.js (they do not run on Windows 7): YouTube goes through QuickJS-NG.
- `yt-dlp -U` can't update these exes (it would fetch an official build that doesn't start on
  Windows 7); it says where updates come from. Mister Download Manager updates them.

## How it is built

[`.github/workflows/build.yml`](.github/workflows/build.yml), every night and on demand:

1. **What to build.** Looks up yt-dlp's latest stable release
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
   MSVC, C runtime linked in; smoke: `--help` and a script run the way yt-dlp runs it; the
   Windows 7 import check.
4. **yt-dlp** ([`scripts/build-ytdlp.ps1`](scripts/build-ytdlp.ps1)): PyInstaller from its
   pinned tag commit with its **bootloader compiled in CI** (the prebuilt ones are deleted first;
   PyInstaller's bootloader targets Windows 7 itself), patched to name KB3063858 when it is
   missing ([`scripts/patch_bootloader.py`](scripts/patch_bootloader.py)); pip, PyInstaller's
   dependencies and yt-dlp's dependencies from yt-dlp's own hashed lock files, with curl_cffi
   built against curl-impersonate's Windows build
   ([`scripts/build_curl_cffi.py`](scripts/build_curl_cffi.py)); then yt-dlp's own
   `bundle/pyinstaller.py`. The build is marked as variant `mdm-win7`, so `yt-dlp -U` explains
   where updates come from instead of replacing itself with an official build that would not
   start on Windows 7. Checks: the exe carries `api-ms-win-core-path-l1-1-0.dll`, `ucrtbase.dll`,
   `vcruntime140.dll`, curl_cffi and libcurl-impersonate; and
   [`scripts/win7_imports.py`](scripts/win7_imports.py) looks every function every carried file
   imports up in a bare Windows 7 SP1's export tables.
5. **Smoke on the runner** ([`scripts/smoke-ytdlp.ps1`](scripts/smoke-ytdlp.ps1)): `--version`,
   `--help`, finds QuickJS-NG, curl_cffi's request handler and its Chrome targets in
   `--list-impersonate-targets`, `-U` points here; plus informational runs: YouTube with QuickJS
   and Bandcamp (which requires impersonation; sites often refuse GitHub's runners). This proves
   the build, **not** Windows 7: that is tested on real Windows 7 machines.
6. **Release**: the four exes, `SHA256SUMS.txt`, `BUILD-INPUTS.json`, licences; a provenance
   attestation. Signing with SignPath is a placeholder step (TODO).

All inputs are pinned in [`pins/build-inputs.json`](pins/build-inputs.json); actions are pinned
by commit SHA and kept current by Dependabot. When yt-dlp moves to a curl_cffi that asks for
another curl-impersonate version, the build stops and says to update that pin.

## Status

- Built from source in CI: CPython 3.14.10 with the PythonWin7 patches, `api-ms-win-core-path`,
  PyInstaller 6.22.3's bootloader, curl_cffi 0.17.0 (with curl-impersonate 2.3.1's libcurl),
  QuickJS-NG 0.18.0. No fallback to prebuilt Python installers.
- Signing: TODO (SignPath).

## Licences

This repository's scripts: [MIT](LICENSE). The release files contain yt-dlp (The Unlicense),
CPython (PSF License), PythonWin7's patches (MIT), `api-ms-win-core-path` (LGPL 2.1, from Wine),
PyInstaller's bootloader (GPL 2.0 or later with the bootloader exception), yt-dlp's Python
dependencies, curl_cffi (MIT), curl-impersonate and the libraries in its libcurl (curl's licence,
BoringSSL's Apache-2.0, MIT, BSD, zlib) and QuickJS-NG (MIT). Details and texts:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
