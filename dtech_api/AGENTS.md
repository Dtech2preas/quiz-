# D-TECH CAPS Question API — Agent Rules

## 1. Mandatory Curriculum Workflow (DBE-First)
Before building any new grade or subject — or auditing/upgrading an existing one — you MUST follow [CURRICULUM_BUILD_SOP.md](CURRICULUM_BUILD_SOP.md) and load the `caps-curriculum-builder` skill:
1. **Stage 0 First:** Audit official South African DBE documents on `education.gov.za` (CAPS policy, latest Annual Teaching Plan Terms 1–4, Exam Guidelines, Cognitive Levels, and DBE Exemplars/Past Papers) and save the verified specification in `curriculum_standards/grade<N>_<subject>_dbe.md` **before** authoring generator code.
2. **Batch Execution:** Build shared builders (`*_common.py`, exact `300/500/200` targets, `>= 6` canonically unique distractors, DBE cognitive + term tags), exact-data `dtech_diagrams.js` SVG renderers, and 3–4 topic generators per batch with full quality-gate & DBE spot-check verification between batches.
3. **Grade Boundaries & Dual-Mode Balance:** Never leak higher/lower grade topics into a grade's banks, never use `"which of the following"` in exam-compatible prompts, never emit `**bold**` markdown or raw `1e-5` notation, and ensure visual topics stay balanced under both `diagrams=none` and `diagrams=svg`.

## 2. Deployment, Mirror & Safety Invariants
- **Two-Repo Parity:** Keep `/data/data/com.termux/files/home/dtech-question-api` (private source of truth) and `/data/data/com.termux/files/home/quiz-/dtech_api` (public mirror) in 0-diff parity on shared files — **except** `frontend/outreach.html` and the `/outreach` blocks in `frontend/_headers`, which must stay **strictly private** to `dtech-question-api`.
- **Oracle VM Runtime:** Production FastAPI runs from `/opt/dtech-question-api` via `systemd` (`sudo systemctl restart dtech-api`), not `~/dtech-question-api`.
- **Verification Gates:** Run `python3 -W error::SyntaxWarning -m py_compile` on modified Python files, `node -c` on JS/Worker files, XML validation (`ET.fromstring`) on modified SVGs, and `test_worker_billing.mjs` on both `node:sqlite` and `FORCE_FALLBACK_SQL=1` whenever `gateway/worker.js` changes.
- **Customer & Security Copy:** Never expose API keys/secrets or internal `"Yoco"` branding in customer-facing UI or docs.
