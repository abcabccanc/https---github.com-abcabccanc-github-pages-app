$ErrorActionPreference = "Stop"

$desktopDir = Join-Path $HOME 'OneDrive\Desktop'
$appDir = Get-ChildItem -LiteralPath $desktopDir -Directory |
  Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'web_study_server.py') } |
  Select-Object -First 1 -ExpandProperty FullName

if (-not $appDir) {
  throw "Could not find the app directory under $desktopDir"
}

$python = 'python'

Set-Location -LiteralPath $appDir

Write-Host "Starting study server in $appDir" -ForegroundColor Cyan
Write-Host "Local URL: http://127.0.0.1:5000" -ForegroundColor Green

& $python '.\web_study_server.py'
