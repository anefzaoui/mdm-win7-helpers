# Build yt-dlp.exe (x64) or yt-dlp_x86.exe for Windows 7 with our own Python and PyInstaller,
# both built from source.
#
#   pwsh scripts/build-ytdlp.ps1 -Arch x64 -Python <python folder> -PyInstaller <checkout> `
#        -YtDlp <checkout> -Channel stable -Origin yt-dlp/yt-dlp -Version 2026.12.06 -Out <dir>
#
# Steps: pip (yt-dlp's hashed lock), PyInstaller's bootloader compiled here with MSVC (the
# prebuilt ones from PyInstaller's git tree are deleted first; patched to name the Windows 7
# update Python needs when it is missing), PyInstaller installed from that tree, yt-dlp's
# dependencies with curl_cffi from its hashed lock (curl_cffi built here against
# curl-impersonate's own Windows build), then yt-dlp's own bundle script; last, a Windows 7
# import check of everything the exe carries.
param(
    [Parameter(Mandatory)] [ValidateSet('x64', 'x86')] [string] $Arch,
    [Parameter(Mandatory)] [string] $Python,
    [Parameter(Mandatory)] [string] $PyInstaller,
    [Parameter(Mandatory)] [string] $YtDlp,
    [Parameter(Mandatory)] [ValidateSet('stable')] [string] $Channel,
    [Parameter(Mandatory)] [string] $Origin,
    [Parameter(Mandatory)] [ValidatePattern('^\d{4}\.\d{2}\.\d{2}(\.\d+)?$')] [string] $Version,
    [Parameter(Mandatory)] [string] $Out
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$py = Join-Path (Resolve-Path $Python).Path 'python.exe'
$repoRoot = Split-Path $PSScriptRoot
$yt = (Resolve-Path $YtDlp).Path
$pyi = (Resolve-Path $PyInstaller).Path
$reqs = Join-Path $yt 'bundle\requirements'
$work = Join-Path ([System.IO.Path]::GetTempPath()) "ytdlp-work-$Arch"
New-Item -ItemType Directory -Force -Path $work | Out-Null

& $py -c "import sys, struct; print(sys.version, struct.calcsize('P') * 8, 'bit')"

Write-Host '::group::pip and build tools (hashed)'
& $py -m ensurepip --default-pip
& $py -m pip install --disable-pip-version-check --require-hashes -r (Join-Path $reqs 'pip.txt')
& $py -m pip install --disable-pip-version-check --require-hashes -r (Join-Path $reqs 'build.txt')
$pyiReqs = Join-Path $work 'pyinstaller-deps.txt'
& $py -I (Join-Path $repoRoot 'scripts\strip_requirement.py') (Join-Path $reqs "win-$Arch-pyinstaller.txt") $pyiReqs pyinstaller
& $py -m pip install --disable-pip-version-check --require-hashes -r $pyiReqs
Write-Host '::endgroup::'

Write-Host "::group::PyInstaller bootloader from source ($Arch)"
Get-ChildItem (Join-Path $pyi 'PyInstaller\bootloader') -Directory |
    Where-Object { $_.Name -ne 'images' } | Remove-Item -Recurse -Force
# Without KB3063858 (or KB2533623), say which Windows update to install instead of failing to
# load python3XX.dll with "The specified procedure could not be found".
& $py -I (Join-Path $repoRoot 'scripts\patch_bootloader.py') $pyi
$targetArch = if ($Arch -eq 'x64') { '64bit' } else { '32bit' }
Push-Location (Join-Path $pyi 'bootloader')
try {
    & $py ./waf all "--target-arch=$targetArch"
} finally {
    Pop-Location
}
$bootDir = if ($Arch -eq 'x64') { 'Windows-64bit-intel' } else { 'Windows-32bit-intel' }
foreach ($exe in 'run.exe', 'runw.exe') {
    if (-not (Test-Path (Join-Path $pyi "PyInstaller\bootloader\$bootDir\$exe"))) { throw "bootloader $bootDir\$exe not built" }
}
& $py -m pip install --disable-pip-version-check --no-deps --no-build-isolation $pyi
& $py -m PyInstaller --version
Write-Host '::endgroup::'

Write-Host '::group::yt-dlp dependencies, with curl_cffi for browser impersonation (hashed)'
# yt-dlp's curl-cffi lock is its default dependencies plus curl_cffi, cffi and pycparser: what
# its official Windows builds carry. All of it from the lock as it is, except curl_cffi itself,
# which scripts/build_curl_cffi.py builds from its sdist (hash from the same lock) against
# curl-impersonate's own Windows build (pinned): there is no 32-bit Windows wheel.
$lock = Join-Path $reqs 'curl-cffi.txt'
$depsReqs = Join-Path $work 'curl-cffi-deps.txt'
& $py -I (Join-Path $repoRoot 'scripts\strip_requirement.py') $lock $depsReqs curl-cffi
& $py -m pip install --disable-pip-version-check --require-hashes -r $depsReqs
New-Item -ItemType Directory -Force -Path $Out | Out-Null
& $py -I (Join-Path $repoRoot 'scripts\build_curl_cffi.py') --arch $Arch --lock $lock --work $work `
    --licenses-out (Join-Path $Out 'curl_cffi-THIRD_PARTY_LICENSES.txt')
Write-Host '::endgroup::'

Write-Host "::group::Build yt-dlp $Version ($Channel)"
Push-Location $yt
try {
    & $py devscripts/update-version.py -c $Channel -r $Origin $Version
    & $py devscripts/set-variant.py 'mdm-win7' -M ('This is an unofficial Windows 7 build from https://github.com/anefzaoui/mdm-win7-helpers ' +
        'and cannot update itself; Mister Download Manager updates it, or get a newer one from that page')
    & $py devscripts/make_lazy_extractors.py
    & $py -m bundle.pyinstaller
} finally {
    Pop-Location
}
$name = if ($Arch -eq 'x64') { 'yt-dlp.exe' } else { 'yt-dlp_x86.exe' }
$built = Join-Path $yt "dist\$name"
if (-not (Test-Path $built)) { throw "$built not built" }
New-Item -ItemType Directory -Force -Path $Out | Out-Null
Copy-Item $built (Join-Path $Out $name)
Copy-Item (Join-Path $yt 'THIRD_PARTY_LICENSES.txt') (Join-Path $Out 'yt-dlp-THIRD_PARTY_LICENSES.txt')
Write-Host '::endgroup::'

Write-Host '::group::What the exe carries (Windows 7 pieces)'
$listing = & $py -m PyInstaller.utils.cliutils.archive_viewer --list --recursive --brief $built | Out-String
$pyDll = (& $py -c "import sys; print('python%d%d.dll' % sys.version_info[:2])").Trim()
foreach ($needed in 'api-ms-win-core-path-l1-1-0.dll', 'ucrtbase.dll', 'vcruntime140.dll', $pyDll, 'python3.dll',
        'curl_cffi\_wrapper.pyd', 'libcurl-impersonate.dll') {
    if ($listing -notmatch [regex]::Escape($needed)) { throw "$name does not carry $needed" }
    Write-Host "carries $needed"
}
Write-Host '::endgroup::'

Write-Host '::group::Windows 7 import check (every function each file imports, against a bare Windows 7 SP1)'
& $py -I (Join-Path $repoRoot 'scripts\win7_imports.py') pyinstaller --arch $Arch $built
Write-Host '::endgroup::'
