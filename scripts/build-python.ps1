# Build CPython for Windows 7 from source: python.org's tag + adang1345/PythonWin7's patches,
# and api-ms-win-core-path-l1-1-0.dll built from adang1345/api-ms-win-core-path's source.
# Output: an installed-style Python folder (python.exe, DLLs, Lib, include, libs) in -Out,
# with the Windows SDK's Universal C Runtime DLLs next to python.exe (app-local, for a
# Windows 7 without KB2999226).
#
#   pwsh scripts/build-python.ps1 -Arch x64 -Source <cpython> -Patches <dir> -ApiMsWinCorePath <checkout> -Out <dir>
#
# Runs on a GitHub-hosted Windows runner with Visual Studio 2022 (v143 toolset).
param(
    [Parameter(Mandatory)] [ValidateSet('x64', 'x86')] [string] $Arch,
    [Parameter(Mandatory)] [string] $Source,
    [Parameter(Mandatory)] [string] $Patches,
    [Parameter(Mandatory)] [string] $ApiMsWinCorePath,
    [Parameter(Mandatory)] [string] $Out
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$Source = (Resolve-Path $Source).Path

$platform = if ($Arch -eq 'x64') { 'x64' } else { 'Win32' }
$buildDirName = if ($Arch -eq 'x64') { 'amd64' } else { 'win32' }
$dllName = 'api-ms-win-core-path-l1-1-0.dll'

Write-Host "::group::api-ms-win-core-path ($Arch) from source"
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$msbuildExe = & $vswhere -latest -requires Microsoft.Component.MSBuild -find 'MSBuild\**\Bin\MSBuild.exe' | Select-Object -First 1
if (-not $msbuildExe) { throw 'MSBuild not found' }
$apiDir = (Resolve-Path $ApiMsWinCorePath).Path
& $msbuildExe (Join-Path $apiDir 'api-ms-win-core-path-l1-1-0.vcxproj') /nologo /m `
    /p:Configuration=Release /p:Platform=$platform "/p:SolutionDir=$apiDir\"
$builtDll = Get-ChildItem -Path $apiDir -Recurse -Filter $dllName |
    Where-Object { $_.FullName -match "\\$platform\\Release\\" } | Select-Object -First 1
if (-not $builtDll) { throw "$dllName was not built for $platform" }
$externalDll = Join-Path $Source "externals\api-ms-win-core-path\$Arch"
New-Item -ItemType Directory -Force -Path $externalDll | Out-Null
Copy-Item $builtDll.FullName (Join-Path $externalDll $dllName)
Write-Host "Built $($builtDll.FullName)"
Write-Host '::endgroup::'

Write-Host '::group::Apply the PythonWin7 patches'
foreach ($name in Get-Content (Join-Path $Patches 'order.txt')) {
    if (-not $name) { continue }
    Write-Host "git apply $name"
    git -C $Source apply --verbose --whitespace=nowarn (Join-Path (Resolve-Path $Patches).Path $name)
}
Write-Host '::endgroup::'

Write-Host "::group::Build CPython ($platform, Release, no Tcl/Tk)"
# -e fetches the externals CPython's own releases use (cpython-source-deps, cpython-bin-deps);
# api-ms-win-core-path is already in externals\, so the patched get_externals.bat skips its download.
& (Join-Path $Source 'PCbuild\build.bat') -e -p $platform --no-tkinter
Write-Host '::endgroup::'

$built = Join-Path $Source "PCbuild\$buildDirName"
$builtPython = Join-Path $built 'python.exe'
if (-not (Test-Path (Join-Path $built $dllName))) { throw "$dllName missing from $built" }
& $builtPython -c "import sys, ssl, ctypes, sqlite3, lzma, bz2, zlib, hashlib; print(sys.version); print(ssl.OPENSSL_VERSION)"

Write-Host '::group::Lay out an installed-style Python'
$temp = Join-Path ([System.IO.Path]::GetTempPath()) "pylayout-$Arch"
& $builtPython (Join-Path $Source 'PC\layout') -v -s $Source -b $built -t $temp --copy $Out `
    --include-dev --include-stable --include-venv
if (-not (Test-Path (Join-Path $Out $dllName))) { throw "$dllName missing from the layout" }
Write-Host '::endgroup::'

Write-Host '::group::Add the Universal C Runtime (Windows SDK redistributable, app-local)'
$redistRoot = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\Redist'
$sdkArch = if ($Arch -eq 'x64') { 'x64' } else { 'x86' }
# Newer SDKs: Redist\10.0.x.y\ucrt\DLLs\<arch>; older ones: Redist\ucrt\DLLs\<arch>.
$ucrt = Get-ChildItem -Path $redistRoot -Directory | Where-Object { $_.Name -match '^\d+(\.\d+)+$' } |
    Where-Object { Test-Path (Join-Path $_.FullName "ucrt\DLLs\$sdkArch\ucrtbase.dll") } |
    Sort-Object { [version]$_.Name } -Descending | Select-Object -First 1
$ucrtDir = if ($ucrt) { Join-Path $ucrt.FullName "ucrt\DLLs\$sdkArch" } else { Join-Path $redistRoot "ucrt\DLLs\$sdkArch" }
if (-not (Test-Path (Join-Path $ucrtDir 'ucrtbase.dll'))) { throw "No Universal CRT redistributable found under $redistRoot" }
Copy-Item (Join-Path $ucrtDir '*.dll') $Out
Write-Host "UCRT from $ucrtDir"
Write-Host '::endgroup::'

& (Join-Path $Out 'python.exe') -c "import sys, ssl; print(sys.executable, sys.version, ssl.OPENSSL_VERSION)"
