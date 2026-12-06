# Third-party notices

The MIT licence in [LICENSE](LICENSE) covers only this repository's own scripts and workflow.
The release files are built from the following projects, under their own licences. Each
release's `BUILD-INPUTS.json` names the exact commit of each one.

## In `yt-dlp.exe` and `yt-dlp_x86.exe`

| Component | Licence | Source |
|---|---|---|
| yt-dlp | The Unlicense | https://github.com/yt-dlp/yt-dlp |
| CPython (the Python interpreter and standard library) | Python Software Foundation License Version 2 | https://github.com/python/cpython |
| Libraries CPython's Windows build bundles (OpenSSL, libffi, zlib, bzip2, liblzma, SQLite, mpdecimal, expat, HACL\*, mimalloc, ...) | their own (Apache-2.0, MIT, BSD, public domain, ...) | as listed in yt-dlp's `THIRD_PARTY_LICENSES.txt` |
| adang1345/PythonWin7 patches, applied to CPython | MIT, Copyright 2022 Aohan Dang (text below) | https://github.com/adang1345/PythonWin7 |
| `api-ms-win-core-path-l1-1-0.dll` | GNU LGPL 2.1, Copyright 2025 Aohan Dang, derived from Wine (Copyright 1993-2025 the Wine project authors) | https://github.com/adang1345/api-ms-win-core-path |
| PyInstaller bootloader and run-time code | GPL-2.0-or-later **with the bootloader exception**, which allows distributing it with programs under any licence | https://github.com/pyinstaller/pyinstaller |
| yt-dlp's Python dependencies (brotli, certifi, charset-normalizer, idna, mutagen, pycryptodomex, requests, urllib3, websockets, yt-dlp-ejs) | their own (MIT, MPL-2.0, BSD, GPL-2.0-or-later, Apache-2.0, Unlicense, ...) | as listed in yt-dlp's `THIRD_PARTY_LICENSES.txt` |
| curl_cffi (Python bindings to libcurl-impersonate; built in CI from its source release, the SHA-256 yt-dlp's `bundle/requirements/curl-cffi.txt` names) | MIT, Copyright (c) 2026 curl_cffi developers | https://github.com/lexiforest/curl_cffi |
| libcurl-impersonate 2.3.1 (`libcurl-impersonate.dll`, from curl-impersonate's own Windows release `v2.3.1`, commit `98de20ee6b6ca6f755d59bc502f819079a3c94ac`; SHA-256 of `libcurl-impersonate-v2.3.1.x86_64-win32.tar.gz` `22753b8eaeb2d69fa4272e0b8282106e6d411195e6515399a21767c26750a64c`, of `libcurl-impersonate-v2.3.1.i686-win32.tar.gz` `edb1a43b9fb61c23f361eb953f6e6a512bed4967132e059abdc20f955178a72b`) | curl-impersonate: MIT | https://github.com/lexiforest/curl-impersonate |
| &nbsp;&nbsp;curl 8.23.0, inside libcurl-impersonate | curl licence (MIT/X derivative), Copyright (c) 1996 - 2026 Daniel Stenberg and many contributors | https://github.com/curl/curl |
| &nbsp;&nbsp;BoringSSL (commit `156c7b75ae9b8c3b3f847acf264f17594c3859fb`, Chrome 150's), inside libcurl-impersonate | Apache-2.0 (with older parts under the OpenSSL and ISC licences) | https://github.com/google/boringssl |
| &nbsp;&nbsp;nghttp2 1.63.0, ngtcp2 1.20.0, nghttp3 1.15.0, c-ares 1.34.9, brotli 1.2.1, inside libcurl-impersonate | MIT | https://github.com/nghttp2/nghttp2, https://github.com/ngtcp2/ngtcp2, https://github.com/ngtcp2/nghttp3, https://github.com/c-ares/c-ares, https://github.com/google/brotli |
| &nbsp;&nbsp;zstd 1.5.7, inside libcurl-impersonate | BSD-3-Clause | https://github.com/facebook/zstd |
| &nbsp;&nbsp;zlib 1.3.1, inside libcurl-impersonate | zlib licence | https://github.com/madler/zlib |
| cffi and pycparser (curl_cffi's dependencies, from yt-dlp's hashed lock) | MIT, BSD-3-Clause | https://github.com/python-cffi/cffi, https://github.com/eliben/pycparser |
| Microsoft Visual C++ runtime (`vcruntime140*.dll`) and Universal C Runtime (`ucrtbase.dll`, `api-ms-win-crt-*.dll`) | Microsoft's redistribution terms (Visual Studio and Windows SDK) | Visual Studio 2022, Windows SDK `Redist\ucrt` |

yt-dlp's own `THIRD_PARTY_LICENSES.txt` is shipped inside each exe and next to it in every
release (`yt-dlp-THIRD_PARTY_LICENSES.txt`), with the full licence texts.
curl_cffi's and every libcurl-impersonate component's licence texts (as curl-impersonate's
release carries them) are next to them in every release, in `curl_cffi-THIRD_PARTY_LICENSES.txt`.
The versions and hashes of libcurl-impersonate's own inputs are pinned in curl-impersonate's
`CMakeLists.txt` at the commit above; its libcurl is the one curl_cffi's official wheels carry.

As upstream's README says, the PyInstaller-bundled executable as a whole is subject to the
licences above, including GPL-licensed parts (mutagen); the complete corresponding source is
public at the commits `BUILD-INPUTS.json` names, and this repository holds everything needed
to rebuild the exes, including with a modified copy of any part (for example the LGPL DLL).

## In `qjs.exe` and `qjs_x86.exe`

| Component | Licence | Source |
|---|---|---|
| QuickJS-NG | MIT, Copyright (c) 2017-2026 Fabrice Bellard, (c) 2017-2024 Charlie Gordon, (c) 2023-2026 Ben Noordhuis, (c) 2023-2026 Saúl Ibarra Corretgé | https://github.com/quickjs-ng/quickjs |
| Microsoft C runtime (statically linked) | Microsoft's redistribution terms (Visual Studio) | Visual Studio 2022 |

## adang1345/PythonWin7 (MIT)

```
Copyright 2022 Aohan Dang

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## QuickJS-NG (MIT)

```
The MIT License (MIT)

Copyright (c) 2017-2026 Fabrice Bellard
Copyright (c) 2017-2024 Charlie Gordon
Copyright (c) 2023-2026 Ben Noordhuis
Copyright (c) 2023-2026 Saúl Ibarra Corretgé

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

## api-ms-win-core-path (LGPL 2.1)

The full licence text is at
https://github.com/adang1345/api-ms-win-core-path/blob/fc05a4ce6093fd6355755f70911c0dc203d554c7/COPYING.LIB
and the source the DLL is built from (in CI, unchanged) is that repository at the commit
`pins/build-inputs.json` names.
