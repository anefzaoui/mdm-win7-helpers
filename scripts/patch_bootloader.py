#!/usr/bin/env python3
"""Make PyInstaller's Windows bootloader say which Windows 7 update is missing.

Python 3.9 and later (python3XX.dll) import AddDllDirectory and RemoveDllDirectory from
kernel32.dll. A Windows 7 SP1 without update KB2533623 (replaced by KB3063858) lacks them, and
the bootloader then fails with "Failed to load Python DLL ... The specified procedure could not
be found". This adds a check before anything else runs: without AddDllDirectory, the program
prints (or, for a windowed program, shows) which update to install and Microsoft's download
link for this Windows (64-bit or 32-bit), and exits with code 3.

    python scripts/patch_bootloader.py <pyinstaller checkout>

Fails if PyInstaller's bootloader/src/main.c no longer looks the way this expects.
"""

import pathlib
import sys

MARK = "mdm-win7-helpers"

CHECK = r'''
/* mdm-win7-helpers: Python 3.9+ imports AddDllDirectory, which Windows 7 SP1 gets from update
 * KB2533623 (replaced by KB3063858). Without it, say so in plain words instead of failing with
 * "Failed to load Python DLL ... The specified procedure could not be found". */
#include <stdio.h>
#define MDM_WIN7_EXIT_UPDATE_NEEDED 3
static int
mdm_win7_update_missing(void)
{
    HMODULE kernel32 = GetModuleHandleW(L"kernel32.dll");
    BOOL windows64 = FALSE;
    wchar_t text[1024];

    if (kernel32 == NULL || GetProcAddress(kernel32, "AddDllDirectory") != NULL) {
        return 0;
    }
#if defined(_WIN64)
    windows64 = TRUE;
#else
    if (!IsWow64Process(GetCurrentProcess(), &windows64)) {
        windows64 = FALSE;
    }
#endif
    _snwprintf_s(text, sizeof(text) / sizeof(text[0]), _TRUNCATE,
        L"This program needs a Windows update that this computer does not have yet:\n"
        L"KB3063858 (it replaces KB2533623). Python, which this program is written in, needs it\n"
        L"to start on Windows 7.\n"
        L"\n"
        L"Install it from Microsoft, restart Windows, then run this program again:\n"
        L"%ls\n",
        windows64
            ? L"https://download.microsoft.com/download/0/8/E/08E0386B-F6AF-4651-8D1B-C0A95D2731F0/Windows6.1-KB3063858-x64.msu"
            : L"https://download.microsoft.com/download/C/9/6/C96CD606-3E05-4E1C-B201-51211AE80B1E/Windows6.1-KB3063858-x86.msu");
#if defined(WINDOWED)
    MessageBoxW(NULL, text, L"Windows update KB3063858 needed", MB_OK | MB_ICONERROR);
#else
    fwprintf(stderr, L"%ls", text);
    fflush(stderr);
#endif
    return 1;
}
'''

CALL = """    if (mdm_win7_update_missing()) {
        return MDM_WIN7_EXIT_UPDATE_NEEDED;
    }
    return pyi_main(global_pyi_ctx);"""


def main():
    main_c = pathlib.Path(sys.argv[1]) / "bootloader" / "src" / "main.c"
    text = main_c.read_text(encoding="utf-8")
    if MARK in text:
        sys.exit(f"{main_c} is already patched")
    anchor = "int _CRT_glob = 0;\n"
    if text.count(anchor) != 1:
        sys.exit(f"{main_c}: expected one '{anchor.strip()}'")
    text = text.replace(anchor, anchor + CHECK, 1)
    # The two Windows entry points (wWinMain for windowed programs, wmain for console ones) come
    # before the POSIX main(); patch those two only.
    entry = "    return pyi_main(global_pyi_ctx);"
    head, sep, posix = text.rpartition("#else /* defined(_WIN32) */")
    if not sep or head.count(entry) != 2 or posix.count(entry) != 1:
        sys.exit(f"{main_c}: the Windows entry points are not where expected")
    text = head.replace(entry, CALL) + sep + posix
    main_c.write_text(text, encoding="utf-8")
    print(f"patched {main_c}")


if __name__ == "__main__":
    main()
