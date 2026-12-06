# Build QuickJS-NG's qjs.exe from source with MSVC, statically linked to the C runtime (no
# vcruntime140.dll or UCRT needed). QuickJS-NG's CMakeLists sets _WIN32_WINNT=0x0601 (Windows 7).
#
#   pwsh scripts/build-quickjs.ps1 -Arch x64 -Source <quickjs checkout> -Out <file.exe>
param(
    [Parameter(Mandatory)] [ValidateSet('x64', 'x86')] [string] $Arch,
    [Parameter(Mandatory)] [string] $Source,
    [Parameter(Mandatory)] [string] $Out
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$platform = if ($Arch -eq 'x64') { 'x64' } else { 'Win32' }
$build = Join-Path ([System.IO.Path]::GetTempPath()) "qjs-build-$Arch"

cmake -S $Source -B $build -G 'Visual Studio 17 2022' -A $platform `
    -DCMAKE_POLICY_DEFAULT_CMP0091=NEW -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded `
    -DBUILD_SHARED_LIBS=OFF
cmake --build $build --config Release --target qjs_exe --parallel

$exe = Join-Path $build 'Release\qjs.exe'
if (-not (Test-Path $exe)) { throw "qjs.exe not built" }
New-Item -ItemType Directory -Force -Path (Split-Path $Out) | Out-Null
Copy-Item $exe $Out

# Smoke: --help names QuickJS-ng and its version (what yt-dlp reads), and a classic script runs
# the way yt-dlp runs it (--script <file>).
$PSNativeCommandUseErrorActionPreference = $false
$help = & $Out --help 2>&1 | Out-String
$PSNativeCommandUseErrorActionPreference = $true
Write-Host $help
if ($help -notmatch 'QuickJS-ng version \S+') { throw 'qjs --help does not name QuickJS-ng and its version' }
$script = Join-Path ([System.IO.Path]::GetTempPath()) "qjs-smoke-$Arch.js"
Set-Content -Path $script -Value 'console.log([1, 2, 3].map((x) => x * 2).join(","));' -Encoding utf8
$result = (& $Out --script $script | Out-String).Trim()
if ($result -ne '2,4,6') { throw "qjs smoke script printed '$result'" }
Write-Host "qjs smoke OK: $result"
