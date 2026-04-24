# Cloudflare Tunnel Quick Setup

This setup keeps your current Japanese study app mostly unchanged.

## Files

- `start_study_server.ps1`: starts the local Python server on `127.0.0.1:5000`
- `start_quick_tunnel.ps1`: starts a Cloudflare Quick Tunnel to `http://127.0.0.1:5000`

## Usage

In one PowerShell window:

```powershell
powershell -ExecutionPolicy Bypass -File .\cf_tunnel\start_study_server.ps1
```

In another PowerShell window:

```powershell
powershell -ExecutionPolicy Bypass -File .\cf_tunnel\start_quick_tunnel.ps1
```

When the tunnel starts, it will print a `https://...trycloudflare.com` URL.

## Notes

- Your computer must stay on while the tunnel is in use.
- Quick Tunnels are good for testing and personal use, but they are not meant to be a permanent production setup.
- If you want a stable custom hostname later, we can switch to a named tunnel.
