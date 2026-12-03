# Dhurjati Sharma — AI-curated GitHub portfolio

A lightweight, animated portfolio for **[github.com/DHURJATI-JS](https://github.com/DHURJATI-JS)**.
An AI reads every repository's README, groups the project as **Social impact** or **Industry & startup**,
and writes a polished summary. Visitors open any project in an MDBootstrap modal (AI overview + the full README).
You can also move a project to **Other** by hand, and show **research-grade projects** with their validators at the top.

FastAPI · Jinja2 · MDBootstrap 9 (CDN) · Icons8 (3D icons + Line Awesome) · 10 languages (incl. Urdu, right to left) · dark/light theme

---

## Quick start (Windows)

The virtual environment `.venv` is already created and filled (Python 3.12, same as Vercel).

```powershell
.venv\Scripts\python main.py
```

Open **http://127.0.0.1:8765** (if the port is busy the next free one is used and printed).
Admin panel: **http://127.0.0.1:8765/admin** — username/password are `ADMIN_USERNAME` / `ADMIN_PASSWORD` in `.env`.

Re-create the venv from scratch if needed:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

---

## How it works

### One JSON file is the single source of truth
`data/portfolio.json` holds **everything** the site shows: repo details, sanitised README HTML,
AI groups + summaries, issues, the activity feed and your profile (bio, age, links…).
Public pages and the public API only read this file (cached in memory) — they never call GitHub or the AI,
so pages are fast and can't hit rate limits.

### The AI (reads each README)
1. **Primary:** your OpenAI-compatible gateway, model `gemma`. On Vercel its address and key come from a
   **sealed** record in the data Gist (see *Auto-update on Vercel* below); locally you can set
   `AI_PRIMARY_URL` / `AI_PRIMARY_KEY` in `.env` to the gateway on your LAN.
2. **Failsafe:** local Docker **Gemma 3 12B** (Ollama) — `AI_FALLBACK_URL=http://127.0.0.1:11434/v1`, model `gemma3:12b`.
3. If both are down, visitors see a keyword-based *preview*; it is **never saved**, so the repo stays “new”
   and the AI analyses it on the next run.

Answers are forced into a strict JSON schema (group, confidence, title, summary, problem, key points,
tech stack, audience). Once saved, a repo's group is **permanent**.

### Admin options (`/admin`)
| Option | What happens |
|---|---|
| **1 · Sync GitHub details** | Refresh repo details, READMEs, issues and activity. No AI, nothing re-grouped. |
| **2 · Categorise NEW repos only** *(recommended)* | Sync, then the AI reads only repos **not yet in the JSON**. Old groups stay. |
| **3 · Re-verify & re-categorise ALL** | Sync, then the AI re-reads every README (optionally overriding your manual choices). |
| Per repo | Change the group (locks it) — **Social impact**, **Industry & startup**, **Other** or one of your own categories (Other and your own are only ever chosen by you, never by the AI) — **Featured**, **Hidden**, re-run AI, or “forget” the result (→ new again). |
| Live preview | A **Live preview** button on a project's card (and in its details) that opens the running project. Every sync fills the link in from the GitHub repo — its About → Website field, else its GitHub Pages site, else a link in its README whose text says *live demo / preview* — and switches the button on. In *Admin → Repositories* you can type your own link, clear it to go back to the repo's link, or switch the button off. Visitors only see the button when a link exists and is switched on. |
| ★ README | One click picks the project shown big at the top of your GitHub profile README (click it again for none). The README's own GitHub workflow reads the choice from `/api/projects` every 15 minutes and rebuilds the README when anything changed — so every sync reaches the README too. This site never calls GitHub for it and needs no extra token. Only a project visible on the site can be picked; if it is later hidden or made private, the README drops it. |
| Card pictures | Each project card shows the repo's GitHub **social preview** (read during sync; one GraphQL call with `GITHUB_TOKEN`, else from the repo page), else the first real picture in its README, else a **generated card** (`/og/<repo>.svg`: name, summary, tech, group colour). |
| Categories | Add your own groups with an icon and a colour (a ready-made **Games** group is included), reorder, rename or delete them (their projects move to Other). |
| Translations | The AI translates each project's title, summary and key points (and your headline/biography) into every site language, once, and saves it. New or changed projects are translated by the daily sync; **Translate missing now** does it on demand. |
| Festivals & occasions | Automatic festival greetings with effects, your own images/greetings per festival, your own occasions, a preview, and **Refresh dates · next 5 years**. See below. |
| Security | Networks blocked after 3 wrong passwords, with **Unblock**. |
| Backup | **Read-only.** *Full backup* scripts (Windows `.cmd`, Mac/Linux `.sh`) mirror-clone every repository — all branches, tags and history — into `GitHub-Backup` in your user folder, and update it on later runs (private repos via GitHub CLI's sign-in; the scripts contain no tokens). Or download a ZIP of every branch of every public repository straight from github.com. Nothing is stored and nothing on GitHub is changed. |
| Research-grade section | An ON/OFF switch (**OFF** by default) plus one card per research project: pick a public repo, add its validators (type, name, organisation, optional proof link), and how, where and when it was used. See below. |
| Profile | Name, headline, biography, age or birth date (age auto-updates), location, education, skills, links… plus on/off switches for your age, GitHub stats, activity and **GitHub followers** (off = the followers tile is gone from the site). |
| Data | Download the JSON. |

### Research-grade projects
* Switch the section **ON/OFF** in `/admin` → *Research-grade section*. It starts **OFF**.
* While it is OFF — or ON but with no card for a repository that is shown on the site — nothing about research
  appears anywhere: no section, no navbar link, no badges, and `/api/research` returns no projects.
* While it is ON, each research project gets a **big card at the very top of the home page** (above everything
  else), with its validators first, then how, where and when it was used. Its normal project card and its modal
  get a “Research-grade” badge and the same validator list.
* Only public repositories that are shown on the site can be picked. If a repo later becomes private, is
  deleted or is hidden, its research card disappears from the site automatically (it stays in `/admin`).
* Data lives in `data/portfolio.json` under `research` (same single source of truth). The profile README
  (`DHURJATI-JS/DHURJATI-JS`) reads `/api/research` and shows the same projects at its top.

### Festivals & occasions
* A greeting **slides down** from the top with a festive effect — snow, glowing diyas, fireworks, Holi colour
  bursts, kites, lanterns, petals, stars & moon, bats — plus festive colours or **your own background image**.
  Visitors can close it (remembered for that festival); “reduce motion” gets a still version.
* **Dates** come from **Google Calendar's public holiday calendars**, checked once a day by the cron job and on
  demand with **Refresh dates · next 5 years** (stores this year + 5). If Google can't be reached, the last good
  copy is kept; before the first check, built-in dates are used.
* **Whose festivals:** the visitor's site language picks the country — English, Hindi, Marathi → India ·
  Urdu → Pakistan · Spanish → Spain & Mexico · French → France · German → Germany · Japanese → Japan ·
  Chinese → China · Russian → Russia. If that country has nothing on, or its calendar failed to load,
  **India** is used.
* In `/admin` → *Festivals & occasions*: automatic / always show one (until a date) / off; per festival: on/off,
  your greeting, your image (https link), the effect; **your own occasions** (birthday, launch day…; one-off or
  every year) for everyone; and **Preview on site** (`/?occasion=<key>`, only works while you are signed in).

### Automation for new repositories
* **Self-hosted / local:** a background loop syncs GitHub and categorises *new* repos every
  `AUTO_SYNC_MINUTES` (default 60).
* **CLI** (no server needed): `.venv\Scripts\python scripts\sync.py` (new only) · `--all` · `--no-ai`.
* **Vercel:** a daily cron job calls `/api/cron/sync` (see below).

### Failsafe AI (Docker)
```powershell
powershell -ExecutionPolicy Bypass -File scripts\start-fallback-ai.ps1
```
Starts Ollama (GPU if available, otherwise CPU) and downloads `gemma3:12b` once (~8 GB).
Start Docker Desktop first.

---

## ⚠️ Deploying to Vercel — read this first

1. **Import the repo in Vercel.** FastAPI is auto-detected from `main.py`; Python 3.12 comes from
   `.python-version`; dependencies from `requirements.txt` (only 4 small packages).
   `.vercelignore` keeps `.venv`, `.env` and local scripts out of the upload.
2. **Set environment variables** in *Project → Settings → Environment Variables* — `.env` is **not** deployed:
   `ADMIN_USERNAME`, `ADMIN_PASSWORD` (or `ADMIN_PASSWORD_HASH` from `scripts/hash_password.py`),
   `SECRET_KEY`, `GITHUB_TOKEN` (recommended), `CRON_SECRET`, plus anything else from `.env.example`.
3. **Vercel's disk is read-only.** Changes made in `/admin` on Vercel go to temporary storage and disappear.
   Pick one:
   * **Recommended:** categorise **locally** (where your gateway is reachable), then commit & push
     `data/portfolio.json` — `python scripts\sync.py` → `git add data/portfolio.json` → `git push`.
   * Or set `STORAGE_BACKEND=gist` + `GIST_ID` + `GIST_TOKEN` (a token with the *gist* scope) so admin
     changes are saved to a GitHub Gist and persist.
4. **Your AI gateway is on your LAN.** Vercel's servers can't reach it (or `localhost`).
   Run the AI locally as in step 3, or use the Cloudflare tunnel below (its address and key reach the site
   sealed, never in plain text). Each AI request handles one repo, so it fits the 60 s function limit
   (`maxDuration` in `vercel.json`).
5. **Cron:** `vercel.json` calls `/api/cron/sync` daily at 03:00 UTC (the Hobby plan allows daily crons).
   It only runs when `CRON_SECRET` is set (Vercel sends it as a Bearer token). It syncs GitHub and
   categorises new repos if an AI endpoint is reachable.
6. **Rate limits** use in-memory counters per serverless instance. For one global limit, point
   `RATELIMIT_STORAGE_URI` at Redis (e.g. Upstash `rediss://…`) and add `redis` to `requirements.txt`.
7. **Static files** (`public/static`) are served by Vercel's CDN with long-term caching; URLs carry
   `?v=<commit>` so every deploy refreshes them.
8. **Library changes for Vercel:** no `httpx`/`requests` (stdlib `http.client`), no `python-dotenv` (built-in
   `.env` loader), no Markdown renderer (GitHub renders READMEs, `nh3` sanitises them), and `uvicorn` is
   only in `requirements-dev.txt`.
9. A GitHub token is strongly recommended: without one GitHub allows only 60 API requests/hour per IP,
   and Vercel IPs are shared.

---

## Security
* **Talisman-style middleware** (`portfolio/security.py`) — Flask-Talisman is Flask-only, so this is a
  FastAPI port of it: fresh **CSP nonce per request**, no `unsafe-inline`, `object-src 'none'`,
  `base-uri 'none'`, HSTS on HTTPS, `nosniff`, Referrer-Policy, Permissions-Policy, COOP.
* **iframes & CORS:** public pages may be embedded (`FRAME_ANCESTORS`, default `*`) and the public JSON API
  allows `CORS_ORIGINS` (default `*`, GET only, no credentials). `/admin` is never frameable.
* **Rate limiting** on every route with slowapi's `@limiter.limit(...)` (login: 5/minute, 30/hour).
* **Login lockout:** 3 wrong admin passwords from one network (IPv4 address or IPv6 /64) block it — every GET and
  POST from it gets *403 Access blocked* before any route runs — until you unblock it in `/admin` → *Security*.
  A signed-in admin session always passes, so you can't lock yourself out of the unblock button. Locked out
  anyway? Sign in from another network, or run `python scripts/unblock_ip.py --all`. Counts and blocks are stored
  in the JSON (`security`), so they hold across every Vercel instance - **without any address**: each network is
  kept as a keyed hash (HMAC with `SECRET_KEY`) and the admin page only shows a masked form such as `203.0.x.x`;
  browser details aren't kept. Note: mobile networks often share one address between many people, so a block can
  affect others on that network until you unblock it.
* **Secrets stay in the backend:** the AI gateway's address and key are never shown in the admin, the API, error
  messages or logs, and reach Vercel only inside a sealed (encrypted + signed) record in the Gist.
* **Admin:** credentials from env, constant-time checks, optional PBKDF2 hash, HMAC-signed HttpOnly
  SameSite=Strict session cookie (changing the password logs everyone out), CSRF tokens + Origin check.
* **README/issue HTML** is sanitised with nh3 (scripts, event handlers, styles, iframes and `javascript:`
  links removed) and rendered under the strict CSP. MDB is loaded with Subresource Integrity hashes.

## Navbar extras
* **Live AI badge** — “● AI online / offline” next to the theme button, **only while you are signed in as
  admin** (visitors see no badge, and `/api/ai-status` answers them 404). The server pings the gateway
  (then the Docker failsafe), caches the answer for 45 s and never exposes internal IPs/URLs. The browser
  refreshes it every minute while the tab is visible.
* **Login** button — becomes **Dashboard** while you are signed in.
* **Language failsafe** — in any language other than English an always-visible **EN** button switches back to
  English, and the language menu shows every language's English name too.

## Public JSON API
`/api/projects` (also `readme_featured`: the ★ README pick — `null` = never picked, `""` = none) ·
`/api/projects/{name}` (incl. README HTML; both take `?lang=hi|mr|ur|es|fr|de|ja|zh|ru` for the
AI-translated text) · `/api/research` (research-grade projects; empty while
switched off) · `/api/profile` · `/api/profile-readme` · `/api/ai-status` (signed in only) · `/healthz`

## Project layout
```
main.py                 entrypoint (Vercel + local)
portfolio/              app: config, store (JSON), github sync, ai, security, i18n, views, routes
portfolio/templates/    Jinja2 pages (home, issues, disclaimer, admin)
public/static/          app.css, app.js, admin.js, icons.svg (Line Awesome by Icons8), favicon
data/portfolio.json     THE data file (commit it)
scripts/                sync.py (CLI), unblock_ip.py, build_icons.py, hash_password.py, start-fallback-ai.ps1
```

## Auto-update on Vercel with a free Cloudflare tunnel

Vercel can't reach your LAN gateway, so a free **Cloudflare quick tunnel** gives it a random
`https://xxxx.trycloudflare.com` address. That address changes every time the tunnel restarts, so the tunnel
script **seals** the current address together with the gateway's `internet_key` (encrypted and signed with
`SECRET_KEY`, `scripts/publish_endpoint.py`) and writes only that sealed record into the data Gist. The site's
backend opens it; nobody else can read or change it, and the address and key never appear on any page, in the
admin, in logs or in this repo.

The tunnel only reaches the gateway's **internet door** (`127.0.0.1:8001`, see the AI Server README). The key
itself never travels over the internet: the site **signs** every request with it (HMAC-SHA256 over the time, a
one-time nonce and the body), the gateway refuses anything unsigned, older than 5 minutes, replayed or changed,
and the site only accepts answers the gateway signed back. The door takes nothing but small text-only chat
requests - no uploads, files or other endpoints. Your LAN door (port 8000) is unchanged.

1. **Token:** GitHub → Settings → Developer settings → *Fine-grained tokens* → Generate:
   *Public repositories* (read-only) + Account permission **Gists: Read and write**. Put it in `.env` as `GITHUB_TOKEN`.
2. **Gist + Vercel variables:** `python scripts/setup_gist.py --vercel-env https://<your-site>.vercel.app`
   creates a secret Gist with `data/portfolio.json`, saves `GIST_ID` to `.env` and writes `.env.vercel`.
   Paste `.env.vercel` into Vercel → *Settings → Environment Variables* (paste into the Key field to import all),
   redeploy, then delete `.env.vercel`.
3. **Tunnel (on the PC that runs the gateway - its internet door only listens on that PC):** double-click `scripts\setup-tunnel.cmd`
   (or `winget install --id Cloudflare.cloudflared`, then
   `powershell -ExecutionPolicy Bypass -File scripts\install-tunnel-task.ps1`). It starts
   `scripts\start-tunnel.ps1` now and at every logon (or put a shortcut to `scripts\start-tunnel.cmd` in your Startup
   folder - only one copy ever runs, so having both is fine): it restarts cloudflared if it stops, republishes the new URL,
   and asks the site to sync + categorise **new** repos every `AUTO_SYNC_MINUTES` (Vercel's own cron also runs daily).
   Log: `%LOCALAPPDATA%\portfolio-tunnel\tunnel.log`. Remove with `install-tunnel-task.ps1 -Remove`.

Quick tunnels are meant for testing (no uptime guarantee, ~200 requests in flight). The AI only works while that
PC and the gateway are on; otherwise new repos show a keyword preview and get categorised on the next run.
`SECRET_KEY` must be the same in the PC's `.env` and on Vercel (otherwise the admin page says the record can't
be opened). The script finds `gateway-keys.json` in `..\AI Server\`; set `AI_GATEWAY_KEYS_FILE` if it lives
elsewhere. Check without uploading anything: `python scripts\publish_endpoint.py --check`.

## Customising
* **Languages:** English, हिन्दी, मराठी, اردو (Urdu, right to left), Español, Français, Deutsch, 日本語, 中文 (Chinese),
  Русский — edit in `portfolio/i18n.py`. To add one, follow the checklist at the top of that file (UI strings,
  AI translation name in `ai.py`, festival country in `occasions.py`, the admin festival list in `admin.js`;
  right-to-left scripts also go in `RTL_LANGS`).
* **Icons:** add a Line Awesome name to `scripts/build_icons.py` and re-run it; 3D icons come from
  `img.icons8.com/3d-fluency`. Icons8 attribution is in the footer — keep it (free-licence requirement).
* **Look & feel:** colour tokens at the top of `public/static/app.css` (dark and light themes).

## Disclaimer
Every project is provided “as is”, without warranty of any kind, and without liability or responsibility —
see `/disclaimer` on the site. The disclaimer text is a general template, not legal advice.

## License
Released under the [MIT License](LICENSE) © 2026 DHURJATI-JS.
Third-party assets (Icons8 3D icons, Line Awesome, MDBootstrap via CDN) remain under their own licences.
