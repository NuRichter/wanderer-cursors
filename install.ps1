# One line install for Windows:
#   irm https://raw.githubusercontent.com/NuRichter/wanderer-cursors/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$url = 'https://github.com/NuRichter/wanderer-cursors/releases/latest/download/Wanderer-Windows.zip'
$folder = Join-Path $env:LOCALAPPDATA 'Cursors\Wanderer-setup'

New-Item -ItemType Directory -Force $folder | Out-Null
Write-Host '  Downloading the Wanderer (about 50 MB)...'
Invoke-WebRequest $url -OutFile "$folder\Wanderer-Windows.zip" -UseBasicParsing
Expand-Archive "$folder\Wanderer-Windows.zip" $folder -Force
Remove-Item "$folder\Wanderer-Windows.zip"
powershell -NoProfile -ExecutionPolicy Bypass -File "$folder\Wanderer-Windows\cursors\setup.ps1"
