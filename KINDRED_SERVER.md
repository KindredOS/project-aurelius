# `kindred-server` Operations Guide — EDU OS (`Edu_AiA`)

Verified runbook for connecting **Kindred EDU OS (`Edu_AiA`)**, the `edu` CLI, and the `edu-mcp` server to the always-on LAN Linux host **`kindred-server`** (`192.168.12.180`), deploying frontend builds and `H1/edu_app.py` updates, and handling known Vite/Caddy/CORS gotchas.

> **Security & Scope:** Never commit or paste raw tokens, passwords, JWT secrets, API keys, or `/etc/kindred/*.env` contents into chat, logs, or docs. `Edu_AiA` belongs strictly to **Kindred OS (`Kindi Dev`)**.
>
> **Workspace Rule:** Always use **`pnpm`** inside `Edu_AiA` (never `npm install`, and never commit a local `package-lock.json`).

---

## 1. Server Identity, Network & SSH Access

| Field | Value |
| --- | --- |
| Hostname | `kindred-server` |
| Hardware | MSI G4101 — AMD EPYC 9115 (16C/32T), 188 GiB RAM, NVIDIA GeForce RTX 5090 (32 GiB VRAM, driver `620.70.10`) |
| OS / Runtime | Ubuntu 24.04.3 LTS (`6.8.0-134-generic`), Python 3.12.3 |
| Active NIC | `enp193s0f3` (MAC `98:b7:85:22:bf:5f`) |
| LAN IPv4 | **`192.168.12.180/24`** |
| IPv6 ULA | `fdfe:5e6c:2e69:98de:9ab7:85ff:fe22:bf5f` |
| SSH User | `deploy` (in `adm` group — `journalctl` works without `sudo`; `sudo` requires an interactive password/TTY) |

> [!IMPORTANT]
> **Router DHCP Reservation Reminder:** Pin `192.168.12.180` to MAC `98:b7:85:22:bf:5f` on the T-Mobile `TMO-G5AR` router so the address remains stable across reboots and DHCP leases.
>
> **Do not connect to `178.156.241.80`:** That is an old reassigned external IP unrelated to `kindred-server`.

### SSH Access (Windows PowerShell 5.1)

```powershell
# Interactive login (key-based auth)
ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180

# Interactive sudo command (requires -t for TTY password prompt)
ssh -t -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "sudo systemctl restart kindred-edu-api kindred-serve"

# Pipe a multi-line bash script safely from PowerShell 5.1 (strips CRLF)
@'
systemctl is-active kindred-edu-api kindred-serve caddy
journalctl -u kindred-edu-api -n 20 --no-pager
'@ | ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "tr -d '\r' | bash -s"
```

---

## 2. Service Map & Caddy Routing

### Active Kindred OS Services

| Service | Listen Address | Role |
| --- | --- | --- |
| `caddy` | `:80` | Reverse proxy (`/api/*`, `/health/*`) & static SPA server (`/var/www/kindred-pdm`) |
| **`kindred-edu-api`** | **`127.0.0.1:8002`** | **Lightweight `H1/edu_app.py` (EDU OS API, Python 3.12 venv)** |
| **`kindred-serve`** | **`:3000`** | **Serves `Edu_AiA` static site (`npx serve -s build -l 3000` in `/srv/kindred/Edu_AiA`)** |
| `kindred-pdh-api` | `127.0.0.1:8001` | Lightweight `H1/pdh_app.py` (Health OS API) |
| `kindred-pdm-api` | `127.0.0.1:8000` | Lightweight `H1/pdm_app.py` (Pulse OS API) |

### Caddy Routes for `Edu_AiA`

From `/etc/caddy/Caddyfile`:

- `GET http://192.168.12.180/health/edu` → `127.0.0.1:8002/health` (`service: "edu_app"`, `mode: "lightweight"`)
- `/api/edu/*` → `127.0.0.1:8002` (`kindred-edu-api`)
- **Important:** Bare `GET http://192.168.12.180/health` routes to `pdm_app` (`:8000`), **not** `edu_app`. Always use `/health/edu` or `/api/edu/health` to confirm EDU OS specifically.

### Filesystem & Permissions Layout

| Path | Ownership / Mode | Purpose |
| --- | --- | --- |
| `/srv/kindred` | `750 kindred:kindred` | Private app root (`deploy` needs `sudo` to inspect/write) |
| `/srv/kindred/Edu_AiA` | `kindred:kindred` | Static site directory currently served by `kindred-serve.service` |
| `/srv/kindred/H1` | `kindred:kindred` | Lightweight H1 entrypoints (`edu_app.py`, `pdh_app.py`, `pdm_app.py`) |
| `/srv/kindred/H1/.venv` | `kindred:kindred` | Python 3.12 venv (no heavy Torch/LLM dependencies) |
| `/srv/kindred/H1/data/Edu_AiA` | `kindred:kindred` | Persistent JSON storage for `Edu_AiA` users & agent check-ins (`writable=True`) |
| `/var/www/kindred-*` | `a+rX` | Publicly readable static SPA roots for Caddy (avoids `403` from `750 /srv/kindred`) |

### Retired / Paused Services & GPU Note

- **`kindred-backend.service`**: Retired legacy monolith (inactive).
- **`vastai`, `vast_metrics`, `vastai_bouncer`, `wg-quick@wg0`**: Non-destructively paused (`inactive`). Vast.ai's cron watchdogs (`vastai_restart_everything`, `vastai_kaalia_update`) are archived in `/srv/kindred/backups/vastai-cron/` so they do not auto-restart on reboot.
- **Future RTX 5090 GPU LLM Inference:** `H1/requirements.txt` pins `torch==2.5.1+cu121`, which does not support Blackwell (`sm_120`). Do **not** install it into `/srv/kindred/H1/.venv`. When enabling full GPU LLM inference later, create a separate virtualenv with **PyTorch 2.7+ (`cu128`)**.

---

## 3. Connecting `Edu_AiA`, `edu` CLI, and `edu-mcp`

### Option A — Local Vite Dev UI (`pnpm dev` on `http://localhost:3001`) → Remote `kindred-server`

Keep your Windows workstation free of local H1 RAM overhead by pointing Vite at `kindred-server`. Add/update these values in your gitignored `Edu_AiA/.env`:

```env
VITE_MODE=LOCAL
VITE_API_URL=http://192.168.12.180/api
```

This works out of the box because `H1/edu_app.py` already includes `http://localhost:3001`, `http://localhost:3003`, and `http://localhost:5173` in its CORS `allow_origins`.

### Option B — `edu` CLI & `edu-mcp` (`edu_ops/config.py`)

Environment variables recognized by `edu_ops/config.py`:

- `EDU_LOCAL_API_URL=http://192.168.12.180/api` (default: `http://192.168.12.180/api`; set to `http://localhost:8000/api` only if running a local Windows H1)
- `EDU_FRONTEND_URL=http://192.168.12.180:3000` (default: `http://localhost:3001`)
- `EDU_MODE=LOCAL`

> [!TIP]
> **`--api-url`, `--frontend-url`, `--target`, and `--json` are global Typer options** — place them **before** the subcommand (`edu --api-url ... status`), not after it.

### Copy-Paste Verification Commands (PowerShell)

```powershell
# 1. Direct HTTP health, ping & static site checks
Invoke-RestMethod http://192.168.12.180/health/edu
Invoke-RestMethod http://192.168.12.180/api/edu/health
Invoke-RestMethod http://192.168.12.180/api/edu/agent/ping
Invoke-WebRequest -UseBasicParsing http://192.168.12.180:3000/ | Select-Object StatusCode

# 2. Target kindred-server for this shell session
$env:EDU_LOCAL_API_URL = "http://192.168.12.180/api"
$env:EDU_FRONTEND_URL = "http://192.168.12.180:3000"

# 3. Run edu CLI checks (targets http://192.168.12.180/api by default; pass global --api-url before subcommand when overriding)
D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api status
D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api diagnostics
D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api topics
D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api smoke

# Optional write/read/delete round-trip test (cleans up synthetic check-ins)
D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api smoke --write-roundtrip
```

*(If `D:\shared\venv\Scripts` is already on your `PATH`, you can invoke `edu` directly. Note that `edu status` checks `<root>/health` (served by `pdm_app` behind Caddy), `/api/edu/health` (`edu_app`), and `/api/edu/agent/ping`.)*

---

## 4. Deploying `Edu_AiA` Static Builds & `H1` Updates — Critical Gotchas

> [!WARNING]
> **Gotcha #1 — Legacy `build/` vs Modern Vite `dist/`:** `kindred-serve.service` currently runs `npx serve -s build -l 3000` inside `/srv/kindred/Edu_AiA` (from the older Create React App layout). Modernized Vite builds (`pnpm build`) output to **`dist/`**, **not** `build/`.
>
> **Gotcha #2 — Cross-Origin CORS (`:3000` → `:80`):** When `Edu_AiA` is served from `http://192.168.12.180:3000` and calls `http://192.168.12.180/api/edu/*` (port `:80`), browsers treat `:3000` → `:80` as cross-origin. `H1/edu_app.py` currently only allows `localhost`/`127.0.0.1` ports in `allow_origins`. Use **Option B (same-origin Caddy proxy)** below, or add `EDU_CORS_ORIGINS` env support to `H1/edu_app.py` (mirroring `H1/pdm_app.py`).
>
> **Gotcha #3 — `pnpm` Monorepo Build:** Always build from `Edu_AiA` with **`pnpm build`** (never `npm install` or `package-lock.json`).

### Option A — Quick Update Keeping `kindred-serve.service` on `:3000`

1. Build with `pnpm build` (ensure `H1/edu_app.py` allows the LAN origin if targeting `:80/api`).
2. Package `dist/` and upload to `~/staging/`:
   ```powershell
   tar -czf edu-dist.tar.gz -C dist .
   ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "mkdir -p ~/staging"
   scp -i "$env:USERPROFILE\.ssh\id_ed25519" edu-dist.tar.gz deploy@192.168.12.180:~/staging/
   ```
3. Either extract into `/srv/kindred/Edu_AiA/build` (matching the existing `ExecStart`) **or** extract into `/srv/kindred/Edu_AiA/dist` and update `ExecStart` to `npx serve -s dist -l 3000` followed by `sudo systemctl daemon-reload`:
   ```powershell
   ssh -t -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "sudo rm -rf /srv/kindred/Edu_AiA/build/* && sudo tar -xzf ~/staging/edu-dist.tar.gz -C /srv/kindred/Edu_AiA/build && sudo chown -R kindred:kindred /srv/kindred/Edu_AiA/build && sudo systemctl restart kindred-serve && rm -rf ~/staging"
   ```

### Option B — Recommended: Serve `Edu_AiA` via Caddy (`/var/www/kindred-edu`)

Same-origin Caddy hosting eliminates both the `build/` vs `dist/` mismatch and cross-origin CORS issues:

1. Build with relative `/api`:
   ```powershell
   $env:VITE_MODE = "LOCAL"
   $env:VITE_API_URL = "/api"
   pnpm build
   ```
2. Publish `dist/` to **`/var/www/kindred-edu`** (never under `750 /srv/kindred` or Caddy returns `403`):
   ```powershell
   tar -czf edu-dist.tar.gz -C dist .
   ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "mkdir -p ~/staging"
   scp -i "$env:USERPROFILE\.ssh\id_ed25519" edu-dist.tar.gz deploy@192.168.12.180:~/staging/
   ssh -t -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "sudo mkdir -p /var/www/kindred-edu && sudo rm -rf /var/www/kindred-edu/* && sudo tar -xzf ~/staging/edu-dist.tar.gz -C /var/www/kindred-edu && sudo chown -R kindred:kindred /var/www/kindred-edu && sudo chmod -R a+rX /var/www/kindred-edu && rm -rf ~/staging"
   ```
3. Disable `kindred-serve.service` and add a `:3000` site block to `/etc/caddy/Caddyfile`:
   ```caddyfile
   :3000 {
   	encode gzip zstd
   	handle /api/edu/* {
   		reverse_proxy 127.0.0.1:8002
   	}
   	handle_path /health/edu {
   		rewrite * /health
   		reverse_proxy 127.0.0.1:8002
   	}
   	handle {
   		root * /var/www/kindred-edu
   		try_files {path} /index.html
   		file_server
   	}
   }
   ```
4. Validate and reload: `sudo systemctl disable --now kindred-serve && sudo caddy validate --config /etc/caddy/Caddyfile && sudo systemctl reload caddy`.

### Updating `H1` (`edu_app.py` / `api/Edu_AiA`) on `kindred-server`

1. Package the changed files from `C:\Users\sheph\Desktop\Kindred OS\Kindi Dev\H1` (exclude `.venv/`, `data/`, `.git/`, `__pycache__/`):
   ```powershell
   tar -czf h1-edu-update.tar.gz -C "C:\Users\sheph\Desktop\Kindred OS\Kindi Dev\H1" edu_app.py api/Edu_AiA
   ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "mkdir -p ~/staging"
   scp -i "$env:USERPROFILE\.ssh\id_ed25519" h1-edu-update.tar.gz deploy@192.168.12.180:~/staging/
   ```
2. Extract, fix ownership, restart `kindred-edu-api`, and clean up `~/staging/`:
   ```powershell
   ssh -t -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "sudo tar -xzf ~/staging/h1-edu-update.tar.gz -C /srv/kindred/H1 && sudo chown -R kindred:kindred /srv/kindred/H1/edu_app.py /srv/kindred/H1/api/Edu_AiA && sudo systemctl restart kindred-edu-api && rm -rf ~/staging"
   ```
3. Verify immediately from PowerShell:
   ```powershell
   D:\shared\venv\Scripts\edu.exe --api-url http://192.168.12.180/api smoke
   ```
4. Delete the local `h1-edu-update.tar.gz` scratch archive.

---

## 5. Day-2 Operations, Logs & Troubleshooting

### Read-Only Health Checks

```powershell
@'
echo "=== Services ==="
systemctl is-active caddy kindred-edu-api kindred-serve kindred-pdh-api kindred-pdm-api
echo "=== Failed Units ==="
systemctl --failed --no-pager
echo "=== Resources ==="
free -h
df -h /
nvidia-smi --query-gpu=name,driver_version,temperature.gpu,memory.used,memory.total --format=csv,noheader
echo "=== Recent edu-api logs ==="
journalctl -u kindred-edu-api -n 30 --no-pager
echo "=== Recent kindred-serve logs ==="
journalctl -u kindred-serve -n 20 --no-pager
echo "=== Recent caddy logs ==="
journalctl -u caddy -n 20 --no-pager
'@ | ssh -i "$env:USERPROFILE\.ssh\id_ed25519" deploy@192.168.12.180 "tr -d '\r' | bash -s"
```

### Common Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Updated UI not showing on `:3000` | `pnpm build` writes to `dist/`, while `kindred-serve` serves `build/` | Copy `dist/` into `build/`, update `ExecStart`, or migrate to Caddy Option B |
| Browser CORS error from `:3000` → `:80/api/edu/*` | `H1/edu_app.py` only allows `localhost`/`127.0.0.1` origins | Use Option B (same-origin Caddy proxy) or add `EDU_CORS_ORIGINS` to `H1/edu_app.py` |
| Caddy returns `403 Forbidden` on static assets | Files placed under `/srv/kindred` (`750 kindred:kindred`) | Serve SPAs from `/var/www/kindred-edu` with `chmod -R a+rX` |
| `sudo: a terminal is required` over SSH | `deploy` requires interactive password for `sudo` | Pass `-t` to `ssh` (`ssh -t deploy@192.168.12.180 "sudo ..."`) |
| `edu: No such option: --api-url` | Flag placed after the subcommand | Place global flags before subcommand: `edu --api-url http://192.168.12.180/api status` |
| `/health` returns `service: "pdm_app"` | Bare `/health` routes to `pdm_app` (`:8000`) | Use `/health/edu` or `/api/edu/health` to verify `edu_app` (`:8002`) |
| Server unreachable >5 min after `sudo reboot` | Host occasionally pauses at BIOS menu | Check physical monitor attached to `kindred-server`, clear BIOS menu, and restart |
| Bash script piped from PowerShell fails with `\r` errors | Windows CRLF line endings | Pipe through `"tr -d '\r' | bash -s"` |
