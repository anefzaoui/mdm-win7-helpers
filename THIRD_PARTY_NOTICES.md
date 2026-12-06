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
| Microsoft Visual C++ runtime (`vcruntime140*.dll`) and Universal C Runtime (`ucrtbase.dll`, `api-ms-win-crt-*.dll`) | Microsoft's redistribution terms (Visual Studio and Windows SDK) | Visual Studio 2022, Windows SDK `Redist\ucrt` |

yt-dlp's own `THIRD_PARTY_LICENSES.txt` is shipped inside each exe and next to it in every
release (`yt-dlp-THIRD_PARTY_LICENSES.txt`), with the full licence texts.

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
