# Ryophisher

Ryophisher is a phishing-awareness simulator. It is meant for controlled training and testing: showing how a login page can be imitated, so people can learn to recognise the signs, in environments where everyone involved has given permission.

**This project is unfinished.** It is not production-ready. The individual login-page demonstrations have no finished UI yet, and most of the work so far has gone into the application logic rather than visual polish.

Contributions are welcome. The author is also actively working on the project.

> **Authorized use only.** Use Ryophisher on systems and with people who have explicitly agreed to take part. Do not use it to collect real credentials or to target people without consent. See [Security and authorized use](#security-and-authorized-use).

## Current status

- Early development; expect rough edges.
- Implemented: the page build step, platform selection in the terminal, the Socket.IO event that pushes the selected page to the browser, static serving of the frontend, and an automatic Cloudflare quick tunnel.
- Not implemented: finished demonstration UIs, a polished landing page, tests, and a production deployment workflow.
- Credential collection is intentionally absent. The browser demo pages receive HTML only and do not send form data to the backend.
- The demo files under `pages/` are placeholders. See [Known limitations](#known-limitations) before you try to run the backend.

## How it works

1. The HTML demonstrations live in `pages/`.
2. `build.js` reads the files in `pages/`, strips the `.html` extension, and writes the HTML into `public/pages.json` as a name-to-HTML map.
3. `backend/server.py` reads `public/pages.json`, prints a platform menu in the terminal, and stores the selected platform.
4. The FastAPI + Socket.IO server serves `public/` at `http://localhost:8000/`. When a browser connects, the server emits the selected platform name.
5. `public/script.js` receives the platform name, looks it up in `pages.json`, and injects the matching HTML into the page container.
6. On each Socket.IO connection, the backend also starts a Cloudflare quick tunnel for `http://localhost:8000` and prints the public URL.

The frontend is served by the backend. There is no separate frontend dev server.

## Features

### Implemented

- Node build script that combines the HTML files into `public/pages.json`.
- Terminal menu for choosing a demonstration platform.
- Socket.IO server that pushes the selected platform to connected browsers.
- Static serving of `public/index.html`, `public/script.js`, and `public/pages.json`.
- Automatic `cloudflared` quick tunnel on browser connection.
- Placeholder HTML files for Facebook, Instagram, LinkedIn, Reddit, and Threads.

### Planned

- Finished, accessible demonstration pages.
- A proper build/dev workflow that includes every file in `pages/`.
- A safer and more controllable Cloudflare tunnel lifecycle.
- Tests and clearer error handling.
- A real landing/selection UI instead of the current placeholder page.

## Technology stack

| Part | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, Uvicorn, python-socketio |
| Terminal UI | Rich, pyfiglet |
| Page build tool | Node.js, `build.js`, nodemon |
| Frontend | Plain HTML, CSS, and JavaScript; Socket.IO browser client loaded from a CDN |
| Development tunnel | Cloudflare Tunnel (`cloudflared`) |


## Project structure

```text
.
├── backend/
│   ├── .gitignore
│   ├── .venv/              # local virtual environment (not committed)
│   ├── requirements.txt
│   └── server.py           # FastAPI/Socket.IO server and platform menu
├── pages/
│   ├── facebook.html
│   ├── instagram.html
│   ├── linkedin.html
│   ├── reddit.html
│   └── threads.html
├── public/
│   ├── index.html          # static shell served by the backend
│   ├── pages.json          # generated page map, read by build.js and server.py
│   └── script.js           # Socket.IO client and page injection
├── .gitignore
├── build.js                # reads pages/*.html and writes public/pages.json
├── package-lock.json
├── package.json
└── README.md
```

`public/pages.json` is generated, but it is kept in the repository because `build.js` imports it and `backend/server.py` reads it at startup.

## Installation

### Prerequisites

- Python 3.12 (the existing virtual environment was created with 3.12.3).
- Node.js 20 or newer and npm. The current lockfile was generated with Node 26.
- `cloudflared`, if you want the automatic Cloudflare tunnel. Local access works without it, but the server will print an error when it tries to launch the tunnel.
- Git, if you are working with a clone of the repository.

Run the commands below from the project root unless a step says otherwise.

### 1. Set up the Python backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead of `source`.

### 2. Install the Node dependencies

From the project root:

```bash
cd ..
npm install
```

This installs `nodemon`, which is used by the page build watcher.

### 3. Environment variables

No environment variables are read by the current code, so no `.env` file is required. If configuration is added later, keep `.env` files local: both `.gitignore` files exclude them.

### 4. Build the page data

`public/pages.json` already exists in the repository. Rebuild it after changing anything in `pages/`:

```bash
node build.js
```

To rebuild automatically while editing, run this in a second terminal from the project root:

```bash
npm run dev
```

`npm run dev` is only a file watcher around `build.js`. It does not start a web server and it does not restart the Python backend. The build script currently skips the last file returned by the filesystem; see [Known limitations](#known-limitations).

## Running the project

### Start the backend

The backend must be started from the `backend/` directory. It reads `../public/pages.json` and serves `../public`, so starting it from another directory will break those paths.

The intended command is:

```bash
cd backend
source .venv/bin/activate
uvicorn server:app --host 0.0.0.0 --port 8000
```

You will be prompted to choose one of the available platforms. Enter its number and press Enter.

**Current startup issue:** this command currently fails after the platform prompt with `RuntimeError: no running event loop`. `server.py` calls `asyncio.create_task(...)` at module import time, before Uvicorn has started its event loop. This is a known bug in the unfinished backend, not a setup problem.

Until it is fixed, a local workaround is to import the app inside a running asyncio loop:

```bash
cd backend
source .venv/bin/activate
python -c '
import asyncio
import uvicorn

async def main():
    import server
    config = uvicorn.Config(server.app, host="0.0.0.0", port=8000)
    await uvicorn.Server(config).serve()

asyncio.run(main())
'
```

This still prints the platform menu. Choose a number after the import prompt, and the server will start on port 8000. The workaround has no auto-reload; stop it with `Ctrl+C` and run it again after changing backend code.

The port matters: the Cloudflare command in `server.py` is hardcoded to `http://localhost:8000`.

### Open the application

With the backend running, open:

```text
http://localhost:8000/
```

The browser connects over Socket.IO, receives the selected platform, and renders the matching HTML from `public/pages.json`. If the page shows only the placeholder text, check the terminal and the browser console for the selected platform name and any errors.

### Rebuild after changing pages

After editing a file in `pages/`:

1. Rebuild `public/pages.json` with `node build.js` or leave `npm run dev` running.
2. Restart the backend, because `server.py` reads `pages.json` only once at startup.
3. Reload the browser.

### Cloudflare for development testing

Cloudflare Tunnel is used for quick, temporary access to the local application. The backend launches this command automatically:

```bash
cloudflared tunnel --url http://localhost:8000
```

`cloudflared` must be installed and available on your `PATH`. The generated `https://*.trycloudflare.com` URL is printed in the terminal that is running the backend.

Keep these points in mind:

- A new quick tunnel is started on **every** Socket.IO connection. The current code does not reuse or stop tunnels cleanly.
- Quick tunnels are public and unauthenticated. Anyone with the URL can reach the local application while the tunnel is running.
- Use a tunnel only for short, authorized development tests with people who know what they are looking at.
- Stop the backend and the tunnel when you are finished and do not share the URL outside the test group.

## Contribution guidelines

Contributions are welcome. Bug fixes, accessibility improvements, new demonstration ideas, and documentation changes are all useful.

### Improving an existing demonstration

1. Go to `pages/`.
2. Open the HTML file you want to improve.
3. Make your changes.
4. Rebuild `public/pages.json` and test the page through the running application.
5. Keep the implementation compatible with the existing architecture: the file is injected into the page container as HTML, and the rest of the app is not rebuilt around it.

### Adding a new demonstration

1. Go to `pages/`.
2. Create a new HTML file.
3. Name it using the convention `[social-media-name].html`, for example `x-twitter.html` or `tiktok.html`.
4. Use a lowercase filename. The filename becomes the key in `public/pages.json` and the name shown in the terminal menu; `public/script.js` also lowercases the selected name when looking it up.
5. Make it a clearly identified awareness demonstration. Add a visible notice and an HTML comment explaining that it is a training page and that no data is collected.
6. Do not collect, transmit, or store real passwords, authentication tokens, or other credentials. Do not post form data to the backend. Do not add analytics, cookies, or third-party tracking to the demonstration.
7. Rebuild the page data and verify the page in the application.

### File naming convention

- Location: `pages/`
- Format: `[social-media-name].html`
- Use lowercase, with hyphens for multi-word names: `facebook.html`, `x-twitter.html`.
- Do not use spaces, uppercase letters, or extra dots in the filename.
- Keep the name stable after contributing: it is the key used by the build output, the terminal menu, and the frontend lookup.

### Before opening a pull request

- Run `npm install` and make sure the build still works.
- Run `node build.js` or `npm run dev` to regenerate `public/pages.json`.
- Start the backend and confirm the new or changed page appears.
- Check that the page works with the keyboard and has readable contrast where possible.
- Do not commit virtual environments, `node_modules`, caches, logs, `.env` files, or editor settings.

## Git hygiene

The repository uses two ignore files:

- `.gitignore` at the project root covers Node dependencies, Python environments and caches, environment files, logs, temporary files, build output, and editor/OS files.
- `backend/.gitignore` covers the backend virtual environment, Python bytecode, test caches, local secrets, and logs.

The following are intentionally **not** ignored:

- `pages/*.html` — the source demonstrations.
- `public/index.html`, `public/script.js` — required frontend assets.
- `public/pages.json` — generated, but required at runtime and imported by `build.js`.
- `package.json`, `package-lock.json` — dependency and script definitions.
- `backend/requirements.txt` — Python dependency list.

If you add new generated output, add it to the appropriate `.gitignore` and make sure the application can still build it from source. Check `git status` before committing.

## Security and authorized use

Ryophisher is for awareness training only.

- Get explicit permission from the organisation and from every person involved before running a simulation.
- Use test accounts and fake data. Never ask for, accept, store, or forward real passwords, tokens, recovery codes, or other authentication data.
- Keep demonstrations local or behind an access-controlled test environment whenever possible.
- Cloudflare quick tunnels are public. Treat the URL as sensitive while it is active and shut it down afterwards.
- Do not use the project to impersonate a brand or person in a way that could deceive the public, and do not deploy it as a real login service.
- Follow the laws and policies that apply to you. If you are unsure whether a test is authorized, do not run it.

The project does not include credential harvesting, and contributions that add it will not be accepted.

## Known limitations

These are current facts about the code, not planned behaviour:

- `backend/server.py` selects a platform at import time and calls `asyncio.create_task()` before an event loop exists. Starting it with plain `uvicorn server:app` currently raises `RuntimeError: no running event loop`. The README shows a temporary local workaround.
- `build.js` loops with `i < files.length - 1`, so the last file returned by `readdir('./pages')` is left out of `public/pages.json`. With the current files, `threads.html` is missing from the generated map.
- `public/pages.json` is read by the backend only once at startup. Rebuilding the file does not update a running server.
- The demonstration pages are placeholders and have no finished UI.
- The Cloudflare tunnel is started on every Socket.IO connection and is not explicitly shut down by the application.
- `npm test` is not configured; it exits with an error.
- There is no separate frontend build or dev server.
- No environment variables are used yet.

## Contributing

If you want to help, start with a small fix or one demonstration page. Keep changes focused, preserve the existing structure, and avoid adding dependencies unless they are needed. If you are changing the build or server behaviour, update the README and the known-limitations list at the same time.
