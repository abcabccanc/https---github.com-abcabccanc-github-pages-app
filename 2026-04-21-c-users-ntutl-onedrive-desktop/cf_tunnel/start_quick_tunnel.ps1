$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$cloudflared = Join-Path $root 'bin\cloudflared.exe'

if (-not (Test-Path -LiteralPath $cloudflared)) {
  throw "cloudflared.exe not found at $cloudflared"
}

Write-Host "Starting Cloudflare Quick Tunnel to http://127.0.0.1:5000" -ForegroundColor Cyan
Write-Host "Look for the trycloudflare.com URL in the output below." -ForegroundColor Yellow

& $cloudflared tunnel --url http://127.0.0.1:5000 --protocol http2
