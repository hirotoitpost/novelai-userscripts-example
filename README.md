# NovelAI Userscripts Example

English | [日本語](docs/README_jp.md)

A full-stack UI application for NovelAI image generation, built on top of the [novelai-sdk](https://github.com/caru-ini/novelai-sdk).  
Login with your NovelAI account and generate images directly from your browser.

> **Disclaimer:** This project is an independent, personal work and is in no way affiliated with, endorsed by, or officially connected to the developers of [novelai-sdk](https://github.com/caru-ini/novelai-sdk) or NovelAI Inc.

## Features

| Status | Feature |
|--------|---------|
| ✅ | NovelAI account login (email + password) |
| ✅ | Image generation with full parameter control |
| ✅ | Settings persistence (localStorage) |
| ✅ | Anlas cost preview before generation |
| ✅ | Streaming generation with live intermediate preview (SSE) |
| ✅ | Anlas consumption estimation (backend) |
| ✅ | Image metadata extraction / erasure |
| ✅ | Metadata management UI |
| ✅ | Image-to-Image mode |
| ✅ | AI assistant (LLM-powered prompt tools via vLLM) |
| 🔄 | Inpainting (planned) |
| 🔄 | Character Reference UI (planned) |
| 🔄 | Vibe Transfer / ControlNet UI (planned) |

## Requirements

- **Python**: 3.10 or higher
- **Node.js**: 20 or higher
- **uv**: Latest (Python package manager)
- **Docker + NVIDIA GPU** (optional): Required for the AI assistant (vLLM)

## Quick Start

### 1. Clone & install dependencies

```bash
git clone https://github.com/hirotoitpost/novelai-userscripts-example.git
cd novelai-userscripts-example

# Python dependencies (creates .venv automatically)
uv sync

# Node.js dependencies
npm install
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed — no API token required for email/password login
```

To enable the AI assistant, also add the following to `.env`:

```
VLLM_BASE_URL=http://localhost:8001/v1
VLLM_MODEL=Qwen/Qwen2-VL-7B-Instruct
VLLM_VISION_BASE_URL=http://localhost:8001/v1
VLLM_VISION_MODEL=Qwen/Qwen2-VL-7B-Instruct
HF_TOKEN=hf_...   # Hugging Face token for model download
```

### 3. Start services

Open **two terminals**:

```bash
# Terminal 1 — FastAPI backend (port 8000)
# --host 0.0.0.0 so devices on the same LAN (e.g. a phone) can reach it too;
# use 127.0.0.1 instead if you only need local access.
uv run python -m uvicorn python.server:app --app-dir src --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — Vite frontend (port 5173)
npm run dev

# Terminal 3 (optional) — vLLM server for AI assistant (requires NVIDIA GPU + Docker)
docker compose up -d
```

On Windows, `scripts/dev-ctl.ps1` starts both services without the `uv run`/`--reload` indirection that has been observed to leave a stuck listening socket behind on this platform — see the script's header comment for details.

Open **http://localhost:5173** in your browser (**https://** once you have made the LAN certificate below).

### Run in Docker

The app (backend + built frontend on port 8000) can also run as a container next to the Ollama service. Stop the dev servers first, since it uses the same `data/` and `outputs/` and the same port:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/dev-ctl.ps1 stop -Target all
docker compose --profile app up -d --build
```

Then open **http://localhost:8000**. See [docs/docker.md](docs/docker.md) for volumes, fonts, logs and how it differs from the dev setup.

### Install on a phone (PWA, HTTPS on the LAN)

Browsers only install a web app (and only run its service worker, which the completion notifications need) over HTTPS.
The app can serve HTTPS on the LAN with a certificate from a local certificate authority, the same idea as mkcert:

1. On the PC, make the certificates (once; the server certificate is valid for 800 days):

   ```bash
   uv run python scripts/make_lan_cert.py
   ```

   This writes `data/certs/` (not committed): `ca.crt`/`ca.key` (the local CA) and `server.crt`/`server.key` for
   `novelai.lan`, `localhost` and the PC's LAN IPv4 addresses. Keep `ca.key` on the PC — anyone with it can issue
   certificates your devices would trust.
2. Restart with `scripts/dev-ctl.ps1 restart` (or start Vite and uvicorn yourself). When `data/certs/server.*`
   exist, both the frontend (5173) and the backend (8000, with `--ssl-certfile/--ssl-keyfile`) serve HTTPS.
3. On the PC, trust the CA so the PC's browser (and the userscripts calling `https://127.0.0.1:8000`) accept it:

   ```powershell
   certutil -user -addstore Root data\certs\ca.crt
   ```

4. On the Android phone (same Wi-Fi), open `https://<PC's IP>:5173/api/lan-ca.crt` (accept the one-time warning),
   then **Settings → Security → Encryption & credentials → Install a certificate → CA certificate** and pick the
   downloaded `novelai-lan-ca.crt`.
5. Open `https://novelai.lan:5173` (when a LAN DNS answers that name) or
   `https://<PC's IP>:5173` in Chrome and choose **Install app** from the menu.

If the PC's IP changes, run `make_lan_cert.py` again (the CA stays the same, so the phone needs nothing new).

`scripts/dev-ctl.ps1` starts both dev servers over HTTPS by default (it falls back to HTTP with a warning when
`data/certs/server.*` are missing). Use `-Http` (or `NAI_HTTPS=0`) for plain HTTP; when you start Vite and uvicorn
yourself, set `NAI_HTTPS=1` for HTTPS. Switch the frontend and the backend together.

The certificate can also come from another local CA, such as a home CA that a reverse proxy (Caddy) already trusts.
Put its root certificate in `data/certs/home-root-ca.pem`: the MCP tools then verify the backend with it, and
`/api/lan-ca.crt` hands it out instead of `ca.crt`.

Hot module replacement is off by default: with it on, Vite reloads the page whenever its connection to the dev
server drops and comes back, which on a phone happens just by opening the file picker and loses whatever was
entered. Reload the browser after changing frontend code, or start Vite with `NAI_HMR=1` to turn it back on.
The MCP tools follow the scheme dev-ctl last started the backend with (`data/run/backend.scheme`); the userscripts call
`http://127.0.0.1:8000`, so change their `API_BASE` while on HTTPS.

### Admin page (LAN only)

`/admin` (the "開発管理者" card on the home page) shows the servers' state and logs, running jobs and external
services (NovelAI token, Ollama, models, certificate), edits `.env` (secrets are shown masked and never sent to the
page in full), restarts the servers or switches http/https, shows storage use, cleans up unused images, backs up
the database, and edits app defaults, image presets and content-guard profiles (the core guard is read-only).

Its API (`/api/admin`) only answers callers inside the LAN: this PC or a private address (also checked through the
Vite proxy's `X-Forwarded-For`), with a `Host`/`Origin` that is this PC, a LAN address or a LAN name such as
`*.lan` — the backend's CORS allows any origin in single-user mode, so without this any site open in a browser could
read it. In [multi-user mode](#multi-user-mode-app_modemulti) it is additionally limited to admins, and `.env` cannot be
edited from the page.

### 4. Log in

Enter your NovelAI account **email** and **password**.  
The backend derives the access key using argon2id (same algorithm as the official client) and authenticates with NovelAI — your raw password is never stored.

NovelAI's login requires reCAPTCHA, and the key this app borrows from novelai.net only works on novelai.net, so email
login often fails with `Login failed (400): Please refresh NovelAI.net`. Use **「アクセストークンで直接ログイン」** instead:
paste the access token (`eyJ…`) from a browser logged in to novelai.net (developer tools).

> **Persistent token:** with `NOVELAI_API_TOKEN=pst-...` in `.env` (a [persistent API token](https://docs.novelai.net)),
> requests keep working when the browser's login token expires. You still log in on the screen.

### Multi-user mode (`APP_MODE=multi`)

By default (`APP_MODE=single`) the app is for one person. With `APP_MODE=multi`, several **invited** people share one
server, each with their own data. The design is in [docs/architecture.md](docs/architecture.md#multi-user-mode-app_modemulti)
and [SECURITY.md](SECURITY.md#multi-user-mode-app_modemulti); the plan and its decisions are in
[docs/multi_user_plan_jp.md](docs/multi_user_plan_jp.md) (Japanese).

1. Add to `.env` (see `.env.example`), then restart the backend:

   ```
   APP_MODE=multi
   APP_MASTER_KEY=...   # python -c "import secrets,base64;print(base64.b64encode(secrets.token_bytes(32)).decode())"
   APP_ALLOWED_ORIGINS=http://localhost:5173,http://novelai.lan:5173   # only for the Vite dev server
   ```

   Keep `APP_MASTER_KEY` safe: if it is lost or changed, no invite or user can be recognised any more. The operator's
   `NOVELAI_API_TOKEN` is never used for anyone's requests in multi-user mode.

2. Invite people and make yourself an admin (on the server PC):

   ```bash
   uv run python scripts/manage_users.py add someone@example.com --note "who"
   uv run python scripts/manage_users.py admin you@example.com
   ```

3. Each person logs in with their NovelAI email, password **and** a novelai.net access token (`eyJ…`); the server checks
   that the token's keystore opens with the key from the email and password. After logging in, register a persistent
   token (`pst-…`) on the home screen so the session keeps working when the login token expires.

4. To keep the data you used in single-user mode, log in once and copy it to your user (the originals stay):

   ```bash
   uv run python scripts/manage_users.py adopt you@example.com
   ```

Other commands: `remove` (revoke an invite), `list`, `export` (ZIP of a user's data under `data/exports/`), `delete`
(remove a user and their data; asks first), `audit` (audit log). The MCP server runs as `APP_MCP_USER`. Ollama / vLLM and
ComfyUI have per-user daily limits (`APP_LIMIT_LLM_PER_DAY`, `APP_LIMIT_VIDEO_PER_DAY`; admins are exempt).

## Usage

### Image Generation

1. Click **「画像生成」** on the home screen
2. Enter a prompt in the left sidebar
3. Adjust parameters (model, size, steps, scale, seed…)
4. Check the **estimated Anlas cost** shown below the generate button
5. Click **「生成する」** or press **Ctrl+Enter**
6. Intermediate preview frames appear live as the model generates each step
7. The final image appears on the right — use the **Download** button to save it

> All prompt and parameter settings are automatically saved to `localStorage` and
> restored on your next visit.

### Prompt & Image Privacy

| Data | Where it lives | Persisted? |
|------|---------------|------------|
| Prompt text | React state (browser memory) | No |
| Generated image | Browser memory (base64) | No — download to save |
| Access token | `localStorage` (browser only) | Until logout |
| Email / Password | Used once for key derivation, then discarded | Never |

## Development

```bash
# Format code
uv run poe fmt

# Lint
uv run poe lint

# Type check
uv run poe check

# Run tests
uv run pytest
```

### Commit Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
{feat|fix|docs|style|refactor|test|chore}: Short description
```

## Project Structure

```
.
├── src/
│   ├── python/                  # FastAPI backend
│   │   ├── server.py            # App entry point
│   │   ├── client.py            # NovelAI client (Bearer token per-request)
│   │   ├── auth_utils.py        # argon2id key derivation + login
│   │   ├── models.py            # Pydantic request/response models
│   │   └── routes/
│   │       ├── auth.py          # POST /api/auth/login
│   │       ├── image.py         # POST /api/image/generate (+ stream, anlas)
│   │       └── metadata.py      # POST /api/metadata/extract|erase
│   └── javascript/              # React + TypeScript frontend
│       ├── api.ts               # Authenticated fetch utility
│       ├── App.tsx              # Router setup
│       ├── context/
│       │   └── AuthContext.tsx  # Login state (localStorage)
│       └── pages/
│           ├── Login.tsx/css    # Email + password login screen
│           ├── Home.tsx/css     # Dashboard
│           └── ImageGenerate.tsx/css  # Image generation UI
├── scripts/
│   ├── generate_cat_garden.py  # Standalone SDK usage example
│   ├── example.user.js         # Tampermonkey-style userscript calling this app's backend
│   ├── export-story.naiscript  # NovelAI in-app script: copies story text to the clipboard
│   │                           # (install via NovelAI's own User Scripts modal, Alt+X)
│   ├── story-import.user.js    # Tampermonkey userscript: reads that clipboard text and
│   │                           # imports it into this app directly — pairs with the script
│   │                           # above for a 2-click NovelAI → app story import, no manual
│   │                           # copy/paste into the app needed
│   └── dev-ctl.ps1             # Windows: start/stop/status for backend + frontend
├── tests/                       # pytest test files
├── docs/                        # Additional documentation
│   ├── README_jp.md             # Japanese README
│   ├── architecture.md          # System architecture & API reference
│   ├── content_guard_jp.md      # Content guards: coverage, DB-backed rules and the edit API (Japanese)
│   ├── gallery_manga_jp.md      # Manga from selected gallery images: script and SFX for a chosen genre (Japanese)
│   ├── manga_import_jp.md       # Manga import: similar-manga and rebuild modes, what is read and kept (Japanese)
│   └── publish_jp.md            # Publishing: metadata-free copies of selected images/books as a ZIP (Japanese)
├── index.html                   # Vite entry point
├── vite.config.ts               # Vite config (API proxy to :8000)
├── pyproject.toml               # Python dependencies & tools
├── package.json                 # Node.js dependencies
└── .env.example                 # Environment variable template
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/auth/login` | Email + password → access token |
| `POST` | `/api/image/generate` | Generate image(s) |
| `POST` | `/api/image/generate/stream` | Streaming generation (SSE) |
| `POST` | `/api/image/anlas` | Estimate Anlas cost |
| `POST` | `/api/metadata/extract` | Extract image metadata |
| `POST` | `/api/metadata/erase` | Erase image metadata |
| `POST` | `/api/llm/prompt-format` | Format prompt with LLM (SSE) |
| `POST` | `/api/llm/char-gen` | Generate character tags (SSE) |
| `POST` | `/api/llm/story-draft` | Generate story draft (SSE) |
| `POST` | `/api/llm/aux-text` | Generate positive/negative pair (SSE) |
| `POST` | `/api/llm/metadata-gen` | Generate full generation params (SSE) |
| `POST` | `/api/llm/reverse-prompt` | Reverse prompt from image (SSE) |

Full interactive docs available at **http://localhost:8000/docs** while the backend is running.

## License

MIT — see [LICENSE](LICENSE) for details.

### Third-party models

These models are downloaded to `data/models/` on first use and are not part of this repository.

- [deepghs/anime_head_detection](https://huggingface.co/deepghs/anime_head_detection) (MIT) — head positions for speech-bubble placement.
- [deepghs/manga109_yolo](https://huggingface.co/deepghs/manga109_yolo) — panel, face, body and text positions when importing manga for structure reference.
  It was trained on [Manga109-s](https://huggingface.co/datasets/hal-utokyo/Manga109-s)
  (Aizawa et al., "Building a Manga Dataset 'Manga109' with Annotations for Multimedia Applications", IEEE MultiMedia, 2020),
  whose terms allow using results of machine-learning experiments but forbid redistributing the dataset.
  The model itself has no stated license, so check with its author (or switch models) before distributing this app or offering it commercially.
  Without it, panels are found from their border lines instead.
- [SmilingWolf/wd-eva02-large-tagger-v3](https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3) (Apache-2.0) — danbooru tags for the reverse prompt
  (image → NovelAI prompt) when the image has no embedded NovelAI metadata. About 1.3 GB.
- [onnx-community/dinov2-small](https://huggingface.co/onnx-community/dinov2-small) (Apache-2.0; ONNX export of
  [facebook/dinov2-small](https://huggingface.co/facebook/dinov2-small)) — compares the shapes of hand-drawn sound effects
  to suggest readings when importing manga. About 88 MB.

## Related Projects

- [novelai-sdk](https://github.com/caru-ini/novelai-sdk) – Community Python SDK (third-party)
- [novelai-image-metadata](https://github.com/NovelAI/novelai-image-metadata) – Metadata tools
- [novelai-script-examples](https://github.com/NovelAI/novelai-script-examples) – Script examples
