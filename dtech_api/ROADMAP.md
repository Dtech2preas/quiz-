# D-TECH CAPS Question Generation API — Plan, Progress, Definition of Perfection & Roadmap

---

## 1. Where We Currently Are (v1.0 Snapshot)
 
We have successfully decoupled D-TECH's core South African CAPS parametric question generators and pure-SVG diagram engine from the quiz platform into this standalone, cloud-ready repository.

### Live Capabilities Right Now
- **108 Live Parametric Topics (Grades 11 & 12):**
  - **Grade 11 (40 topics across 5 subjects):** Mathematics (9), Physical Sciences (10), Mathematical Literacy (7), Agricultural Sciences (4), Life Sciences (10 — true South African CAPS Grade 11 curriculum).
  - **Grade 12 (68 topics across 7 subjects):** Mathematics (10), Physical Sciences (15), Life Sciences (10 scripts / 10 topics including split Paper 1 & Paper 2 Meiosis), Mathematical Literacy (6), Accounting (8), Technical Mathematics (8), Technical Sciences (10).
- **69 Pure-SVG Curriculum Diagram Renderers (`dtech_diagrams.js` + `render_svg.js`):**
  - Renders crisp, inline `<svg>` diagrams on demand without external image assets or answer leaks.
- **Root-Deployable Cloud Run Engine (`Dockerfile`, `main.py`, `engine.py`, `registry.py`):**
  - Executes generators purely in memory (zero disk writes), supports custom seeds (with safe fallback), maintains an LRU pool cache, and filters cleanly by **Grade**, **Subject**, **Topic** (`single`, `comma-list`, or `all`), **Difficulty** (`easy`, `medium`/`middle`, `hard`, `mixed`), **Count** (`1–500`), **Mode** (`mcq` vs `exam`), and **Diagrams** (`svg`, `config`, `none`).
- **Cloudflare Edge Architecture Ready:**
  - `gateway/worker.js` + `gateway/wrangler.toml` ready for `https://qapi.dtech-services.co.za` (edge caching `/v1/catalog`, CORS, edge input validation).
  - `frontend/index.html` ready for Cloudflare Pages (`Build output directory: frontend`), defaulting to `https://qapi.dtech-services.co.za`.
- **Auth Intentionally Off in v1:** Fast, frictionless testing and debugging before introducing API keys and billing enforcement.

---

## 2. Plain Progress Log

- **[Done] Phase A — Grade 12 Foundation:** Built 68 CAPS parametric Grade 12 topics and the core `dtech_diagrams.js` pure-SVG engine in the main `quiz-` platform.
- **[Done] Phase B — Grade 11 Full Upgrade (40 Topics / 40,000 Questions):**
  - Rebuilt Paper 2 Mathematics, upgraded Physical Sciences, Mathematical Literacy, and Agricultural Sciences with zero-dependency parametric builders (`< 4.5s` per subject).
  - Replaced cloned Grade 12 Life Sciences with 10 authentic Grade 11 CAPS topics and fixed diagram answer leaks.
  - Added 12 new SVG renderers (bringing total to 69) verified with 0 failures across 14,655 diagrams.
- **[Done] Phase C — Standalone Question API Extraction (`v1.0`):**
  - Packaged all 107 generator scripts + helpers into this clean standalone repository structure.
  - Built framework-agnostic handlers powering both FastAPI (`main.py` for Google Cloud Run) and zero-dependency local testing (`dev_server.py`).
  - Added batch SVG rendering, Cloudflare Worker gateway (`qapi.dtech-services.co.za`), Cloudflare Pages `frontend/`, CI verification, and Wrangler deploy workflow.

---

## 3. What Perfection Looks Like (North Star)

A truly world-class **D-TECH Question Generation Engine** hits five standards:

1. **Complete Grades 6–12 CAPS Coverage:**
   Every South African CAPS grade, subject, and paper runs true parametric generators (not static JSON banks), with rich cognitive tiers (Knowledge, Routine Procedures, Complex Procedures, Problem Solving).
2. **Zero Hallucinations, Zero Leaks, Engineered Distractors:**
   Every answer is computed deterministically from verified formulas/rules; every distractor represents a realistic learner mistake; every diagram matches the generated numbers cleanly without spoiling the answer.
3. **True Infinite On-Demand Parameterization & Speed:**
   Generators natively accept `(count, difficulty, subtopics, seed)` and exit early once `count` is satisfied, dropping latency from ~250ms per batch to **< 50ms P95**—even at high concurrency—while guaranteeing fresh variations on every call so content cannot be scraped by slicing a fixed 1,000-question dump.
4. **Multi-Format Assessment Output:**
   One engine powering multiple paid products:
   - Raw JSON for EdTech apps & WhatsApp/Telegram bots (`mode=mcq`)
   - Clean test + marking memorandum pairs (`mode=exam` + reproducible `seed`)
   - Ready-to-print School Worksheet & Memo PDFs for teachers and tutors
5. **95%+ Margin Sustainable Unit Economics:**
   Cloudflare edge filtering + KV quotas protect Google Cloud Run from abuse, keeping infrastructure costs pennies per 100,000 questions—allowing pricing far below any human authoring team or LLM API.

---

## 4. Future Goals & Roadmap

### Milestone 1 — Live Deployment & Public Smoke Test (`v1.1` — Immediate Next)
- [ ] Connect this repo to **Google Cloud Run** (`us-central1`, `/Dockerfile`, $1/$5 budget alert).
- [ ] Deploy `gateway/worker.js` via GitHub Actions (`CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUD_RUN_URL` secrets) and map `qapi.dtech-services.co.za`.
- [ ] Connect `frontend/` to **Cloudflare Pages** and verify live end-to-end requests on `https://qapi.dtech-services.co.za`.

### Milestone 2 — Engine Optimization (`v1.2`)
- [ ] Refactor high-traffic generators to accept native `target_count` & `target_difficulty` so generating `20` hard questions doesn't build all `1,000` internally first.
- [x] Replace per-batch Node subprocess calls with a persistent warm Node worker process inside the container so `diagrams=svg` renders cleanly (`--server` mode in `render_svg.js`).

### Milestone 3 — Grade 6–10 Parametric Expansion (`v1.3`)
- [ ] Write genuine parametric CAPS generators for **Grade 10** (Mathematics, Physical Sciences, Life Sciences, Math Lit), then Grades 8–9 and Grade 6.
- [ ] Drop them into `generators/grade10/...` (auto-discovered by `registry.py`).

### Milestone 4 — V2 Auth, Quotas & Key Management (`v2.0`)
- [x] Enforce `X-Gateway-Secret` between `gateway/worker.js` and origin (`handlers.py` / `main.py`) so nobody can bypass edge limits.
- [x] Add `X-API-Key` + Cloudflare KV monthly usage metering, RPM rate limiting & `/v1/usage` in `gateway/worker.js`.
- [x] Add tiered plan quotas (`free`, `indie`, `school`, `unlimited`) and an Admin Key Management API + `frontend/admin.html` console (bind `API_KEYS_KV` + set `ADMIN_SECRET` & `GATEWAY_SECRET` to activate; payment processor deferred for later).

### Milestone 5 — Teacher Printable Exam & Memo Studio (`v3.0`)
- [ ] Build a clean no-code interface on top of `mode=exam` + `seed` + `diagrams=svg` so South African teachers and tutors can generate randomized tests + marking memorandums as downloadable PDFs in 10 seconds.
