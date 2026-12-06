# Smoke-test a built yt-dlp on the runner: --version, --help, that it finds QuickJS-NG and that
# browser impersonation (curl_cffi) is available. With -YouTube, also solve a YouTube page with
# QuickJS; with -Impersonation, extract from a site that requires impersonation (no download).
# This proves the build works; it does not prove Windows 7 (that needs a Windows 7 machine).
param(
    [Parameter(Mandatory)] [ValidateSet('x64', 'x86')] [string] $Arch,
    [Parameter(Mandatory)] [string] $Dir,
    [Parameter(Mandatory)] [string] $Qjs,
    [Parameter(Mandatory)] [string] $Version,
    [switch] $YouTube,
    [switch] $Impersonation
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$suffix = if ($Arch -eq 'x64') { '' } else { '_x86' }
$exe = Join-Path $Dir "yt-dlp$suffix.exe"
$qjsExe = Join-Path $Qjs "qjs$suffix.exe"
foreach ($f in $exe, $qjsExe) { if (-not (Test-Path $f)) { throw "$f missing" } }

if ($YouTube) {
    # "Me at the zoo": tiny, old, stable. --simulate: no download.
    & $exe --ignore-config --no-js-runtimes --js-runtimes "quickjs:$qjsExe" -v --simulate `
        --print '%(id)s %(format_id)s %(title)s' 'https://www.youtube.com/watch?v=jNQXAC9IVRw'
    exit 0
}

if ($Impersonation) {
    # Bandcamp refuses to work without impersonation (require_impersonation); --simulate: no download.
    & $exe --ignore-config -v --simulate --print '%(id)s %(title)s' 'https://youtube-dl.bandcamp.com/track/youtube-dl-test-song'
    exit 0
}

$got = (& $exe --version | Out-String).Trim()
Write-Host "yt-dlp --version: $got"
if ($got -ne $Version) { throw "--version printed '$got', expected '$Version'" }

$help = & $exe --help | Out-String
if ($help -notmatch '--js-runtimes') { throw '--help looks wrong' }
Write-Host "yt-dlp --help: $($help.Length) characters"

# -v with no URL prints the debug header (Python, variant, JS runtimes) and then exits with 2.
$PSNativeCommandUseErrorActionPreference = $false
$debug = & $exe --ignore-config --no-js-runtimes --js-runtimes "quickjs:$qjsExe" -v 2>&1 | Out-String
$PSNativeCommandUseErrorActionPreference = $true
Write-Host $debug
if ($debug -notmatch 'JS runtimes: .*quickjs-ng') { throw 'yt-dlp did not find QuickJS-NG' }
if ($debug -notmatch 'mdm-win7') { throw 'the build variant (mdm-win7) is not set' }
if ($debug -notmatch 'Request Handlers: .*curl_cffi') { throw 'yt-dlp has no curl_cffi request handler' }

$targets = & $exe --ignore-config --list-impersonate-targets 2>&1 | Out-String
Write-Host $targets
if ($targets -notmatch '(?m)^Chrome-\S+\s+\S+\s+curl_cffi\s*$') { throw '--list-impersonate-targets shows no Chrome target from curl_cffi' }
if ($targets -match 'unavailable') { throw '--list-impersonate-targets says impersonation is unavailable' }

$PSNativeCommandUseErrorActionPreference = $false
# Ask for another version so yt-dlp gets past "up to date" to its updatability check.
# On a copy, so a failure here can never replace the exe that gets released.
$probe = Join-Path ([System.IO.Path]::GetTempPath()) "update-probe$suffix.exe"
Copy-Item $exe $probe -Force
$update = & $probe --ignore-config --update-to 'yt-dlp/yt-dlp@2025.09.05' 2>&1 | Out-String
$PSNativeCommandUseErrorActionPreference = $true
Write-Host $update
if ($update -notmatch 'mdm-win7-helpers') { throw '--update-to does not refuse with a pointer to this repository (it must not replace itself with an official build)' }
Write-Host 'smoke OK'
# The probes above end with expected non-zero exit codes; the runner would report the last one.
exit 0
