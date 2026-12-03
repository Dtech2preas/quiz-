# D-TECH CAPS Question Generation API

Deterministic, parametric South African CAPS question generator API serving **Grades 11 & 12 (108 topics, 12 subject catalogs)** with engineered misconception-based distractors and **69 zero-leak pure-SVG diagram engines**.

- **API Gateway Endpoint:** `https://qapi.dtech-services.co.za` (Cloudflare Worker in `gateway/worker.js`)
- **Compute Backend:** Google Cloud Run (`Dockerfile` + FastAPI `main.py` + `engine.py` + `generators/`)
- **Web Playground UI:** `frontend/index.html` (Cloudflare Pages, `Build output directory: frontend`)
- **Current Auth Mode:** Open `v1` (no API keys required during initial bring-up & testing)

---

## Documentation
- **[ROADMAP.md](ROADMAP.md)** — Current status (`v1.0`), plain progress log, definition of perfection, and ordered future goals (`v1.1` → `v3.0`).
- **[information.txt](information.txt)** — Full API specification, folder layout, Cloud Run & Cloudflare deployment guide, and how to drop in new grades/subjects.

---

## Quick Local Run (Zero External Packages Needed)

```bash
python3 dev_server.py --port 8080
```

Test immediately:
```bash
curl "http://localhost:8080/v1/questions?grade=12&subject=mathematics&topic=calculus&difficulty=hard&count=20&diagrams=svg"
```

Or serve the frontend playground locally:
```bash
python3 -m http.server 8090 --directory frontend
```
Then open `http://localhost:8090` and click **Switch to Localhost (:8080)**.

---

## Required GitHub Secrets for Auto-Deploying `gateway/worker.js`

Add these 2 secrets under **Repo Settings -> Secrets and variables -> Actions**:
- `CLOUDFLARE_API_TOKEN` — Cloudflare API token with *Edit Cloudflare Workers* permission
- `CLOUDFLARE_ACCOUNT_ID` — Your Cloudflare Account ID

*(Worker `sparkling-lake-f2d4` / `sparkling-lake-f2d4.dtech2j.workers.dev` keeps `keep_vars = true`, so `CLOUD_RUN_URL` and custom domain `qapi.dtech-services.co.za` managed in the Cloudflare Dashboard are preserved on every deploy.)*
