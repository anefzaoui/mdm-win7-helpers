#!/usr/bin/env python3
"""Build and install curl_cffi (browser impersonation for yt-dlp) for Windows 7.

    python scripts/build_curl_cffi.py --arch x64|x86 --lock <yt-dlp's curl-cffi.txt>
        --work <dir> --licenses-out <file>

curl_cffi is a small Python extension (built here with MSVC, against the Python this
repository builds) around libcurl-impersonate: curl built with BoringSSL so that its TLS and
HTTP/2 look like a browser's. The steps:

1. curl_cffi's source release (sdist), the version yt-dlp's own lock (`bundle/requirements/
   curl-cffi.txt`) names, checked against that lock's SHA-256.
2. libcurl-impersonate from curl-impersonate's own Windows release, the version that sdist asks
   for, checked against the SHA-256 in `pins/build-inputs.json`. The same build curl_cffi's
   official wheels carry; it runs on Windows 7 (its BoringSSL falls back to RtlGenRandom where
   Windows 7 has no ProcessPrng, and its import tables only name functions Windows 7 SP1 has:
   `scripts/win7_imports.py` checks that on every build). There is no official 32-bit Windows
   wheel, so both architectures are built the same way, from these two inputs.
3. The wheel built with `pip wheel --no-build-isolation` (setuptools and cffi are already
   installed from yt-dlp's hashed locks), installed, and libcurl-impersonate.dll put next to
   curl_cffi's extension, where Python's loader looks for it and PyInstaller finds it.
4. The licence texts (curl_cffi's and every component of libcurl-impersonate's) written to
   --licenses-out, for the release.
"""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest):
    print(f"download {url}")
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)


def lock_entry(lock, package):
    """(version, {sha256}) of one package in a `uv pip compile` lock."""
    text = pathlib.Path(lock).read_text(encoding="utf-8")
    match = re.search(rf"^{re.escape(package)}==([^\s;]+)[^\n]*\n((?:[ \t]+.*\n)+)", text, re.M | re.I)
    if not match:
        sys.exit(f"{lock}: no {package} entry")
    return match.group(1), set(re.findall(r"--hash=sha256:([0-9a-f]{64})", match.group(2)))


def safe_extract(archive, dest):
    dest = pathlib.Path(dest).resolve()
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            target = (dest / member.name).resolve()
            if dest not in target.parents and target != dest:
                sys.exit(f"{archive}: {member.name} would land outside {dest}")
            if member.issym() or member.islnk():
                sys.exit(f"{archive}: links are not expected ({member.name})")
        tar.extractall(dest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--arch", required=True, choices=["x64", "x86"])
    parser.add_argument("--lock", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--licenses-out", required=True)
    args = parser.parse_args()

    bits = 64 if sys.maxsize > 2**32 else 32
    if bits != (64 if args.arch == "x64" else 32):
        sys.exit(f"--arch {args.arch} but this Python is {bits}-bit")
    work = pathlib.Path(args.work) / "curl_cffi"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    pins = json.loads((ROOT / "pins" / "build-inputs.json").read_text(encoding="utf-8"))["curl_impersonate"]

    # 1. curl_cffi's sdist, as yt-dlp's lock names it.
    version, hashes = lock_entry(args.lock, "curl-cffi")
    with urllib.request.urlopen(f"https://pypi.org/pypi/curl-cffi/{version}/json", timeout=60) as r:
        release = json.load(r)
    sdists = [u for u in release["urls"] if u["packagetype"] == "sdist"]
    if len(sdists) != 1:
        sys.exit(f"curl-cffi {version}: expected one sdist on PyPI, found {len(sdists)}")
    sdist = work / sdists[0]["filename"]
    download(sdists[0]["url"], sdist)
    got = sha256(sdist)
    if got not in hashes:
        sys.exit(f"{sdist.name}: SHA-256 {got} is not in {args.lock}")
    print(f"{sdist.name}: SHA-256 {got}, as yt-dlp's lock says")
    safe_extract(sdist, work)
    src = work / sdist.name[: -len(".tar.gz")]

    # 2. libcurl-impersonate, the version the sdist asks for, pinned by SHA-256.
    wanted = re.search(r'^__version__ = "([^"]+)"', (src / "scripts" / "build.py").read_text(encoding="utf-8"), re.M)
    if not wanted or f"v{wanted.group(1)}" != pins["tag"]:
        sys.exit(f"curl_cffi {version} asks for libcurl-impersonate {wanted and wanted.group(1)}; "
                 f"pins/build-inputs.json has {pins['tag']}: update the pins (version, commit, both SHA-256)")
    lib = pins["libcurl"][args.arch]
    archive = work / lib["asset"]
    download(f"https://github.com/{pins['repo']}/releases/download/{pins['tag']}/{lib['asset']}", archive)
    got = sha256(archive)
    if got != lib["sha256"]:
        sys.exit(f"{archive.name}: SHA-256 {got}, pinned {lib['sha256']}")
    print(f"{archive.name}: SHA-256 {got}, as pinned")
    unpacked = work / "libcurl"
    safe_extract(archive, unpacked)
    # Where curl_cffi's scripts/build.py looks (libs.json: lib64 / lib32), laid out the way its
    # own download step leaves it, so that step finds the library and downloads nothing.
    libdir = src / ("lib64" if args.arch == "x64" else "lib32")
    shutil.copytree(unpacked, libdir)
    for f in list((libdir / "lib").glob("*.lib")) + list((libdir / "lib").glob("*.dll")):
        shutil.move(str(f), str(libdir / f.name))
    dll = libdir / "libcurl-impersonate.dll"
    if not dll.is_file():
        sys.exit(f"{archive.name} has no lib/libcurl-impersonate.dll")

    # 3. The wheel, installed, and the DLL next to the extension.
    wheels = work / "wheels"
    subprocess.run([sys.executable, "-m", "pip", "wheel", "--disable-pip-version-check", "--no-deps",
                    "--no-build-isolation", "-w", str(wheels), str(src)], check=True)
    built = list(wheels.glob("curl_cffi-*.whl"))
    if len(built) != 1:
        sys.exit(f"expected one curl_cffi wheel, found {built}")
    subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-deps",
                    "--force-reinstall", str(built[0])], check=True)
    package = pathlib.Path(importlib.util.find_spec("curl_cffi").submodule_search_locations[0])
    shutil.copy2(dll, package / dll.name)
    print(f"{dll.name} ({sha256(dll)}) -> {package}")
    check = "import curl_cffi, curl_cffi.requests; print('curl_cffi', curl_cffi.__version__, '|', curl_cffi.__curl_version__)"
    subprocess.run([sys.executable, "-c", check], check=True)

    # 4. Licences.
    parts = [("curl_cffi", src / "LICENSE")]
    parts += [(p.name, p) for p in sorted(unpacked.glob("LICENSE*"))]
    if len(parts) < 3:
        sys.exit(f"{archive.name}: no licence files")
    text = [f"Licences of curl_cffi {version} and libcurl-impersonate {pins['tag']} "
            f"(https://github.com/{pins['repo']}/tree/{pins['commit']}), as carried in yt-dlp.exe and yt-dlp_x86.exe.\n"]
    for name, path in parts:
        title = "curl-impersonate" if name == "LICENSE" else name.replace("LICENSE_", "").lower()
        if name == "curl_cffi":
            title = "curl_cffi"
        text.append(f"\n{'=' * 78}\n{title}\n{'=' * 78}\n\n{path.read_text(encoding='utf-8', errors='replace').strip()}\n")
    out = pathlib.Path(args.licenses_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(text))
    print(f"licences: {', '.join(n for n, _ in parts)} -> {out}")


if __name__ == "__main__":
    main()
