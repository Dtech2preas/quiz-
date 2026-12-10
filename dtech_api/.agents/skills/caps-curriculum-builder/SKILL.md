---
name: caps-curriculum-builder
description: >-
  Use this skill whenever adding, auditing, or upgrading any South African DBE CAPS
  grade, subject, or topic question generator in D-TECH Question API. Enforces the
  mandatory DBE-First (education.gov.za) audit, curriculum standard documentation,
  batch-by-batch authoring, SVG diagram preparation, quality gates, and live deployment.
---

# D-TECH CAPS Curriculum Builder Workflow

Follow [CURRICULUM_BUILD_SOP.md](../../../CURRICULUM_BUILD_SOP.md) end-to-end whenever building or upgrading any grade/subject. Never invent syllabus scope or difficulty levels from memory.

## Execution Flow

### 1. Stage 0 — Official DBE Website Audit (Mandatory First Step)
1. Query `education.gov.za` for the target **Grade** and **Subject**:
   - CAPS Policy Statement & topic scope boundaries
   - Latest Annual Teaching Plan (ATP Terms 1–4)
   - Paper 1 & Paper 2 structure and mark weightings
   - Official DBE Cognitive Level percentages (`Knowledge`, `Routine Procedures`, `Complex Procedures`, `Problem-Solving`)
   - Exemplars, common papers, marking memoranda, and exact notation rules
2. Write or read `curriculum_standards/grade<N>_<subject>_dbe.md` containing:
   - Official sources checked
   - Paper & Term 1–4 topic table mapped to generator slugs
   - Explicit **IN-SCOPE vs OUT-OF-SCOPE Grade Boundary Guardrails**
   - DBE cognitive-level -> `easy` (300) / `medium` (500) / `hard` (200) rubric
   - Multi-step memo & SA notation conventions (`(x; y)`, `"correct to TWO decimal places"`)
   - Exact-data SVG diagram inventory (`dtech_diagrams.js`)

### 2. Stage 1 — Shared Builder & Exact-Data SVG Renderers
1. Create or update `generators/grade<N>/<subject>/<prefix>_common.py`:
   - Enforce `300 easy / 500 medium / 200 hard` (`len == 1000`), `>= 6` canonically unique distractors, DBE cognitive + CAPS `term` tags, and clean sign/LaTeX formatters.
2. Add any required exact-data SVG renderers to `dtech_diagrams.js` (escape `&`/`<`/`>` in `<text>`), verify with `node -c dtech_diagrams.js`, and check XML validity with `xml.etree.ElementTree.fromstring`.
3. Register the new grade/subject in `INDEV_GRADES` / `INDEV_GRADE_SUBJECTS` (`registry.py`) so it can deploy to Oracle VM and sync immediately with `quiz-` for unlimited zero-quota Admin Testing in `admin.html` (`In-Dev Curriculum Lab`) while remaining hidden from public API/UI routes until sign-off.

### 3. Stage 2 & Stage 3 — Batch-by-Batch Authoring & Verification
- Work in batches of **3–4 topics** (Paper 1 topics first, then Paper 2).
- Aim for **14–20 distinct parametric archetypes per topic** across **4–10 subtopics**.
- Attach diagrams on **~40–50%** (`counter % 2 == 0`) on visual topics so `diagrams=none` and `diagrams=svg` both stay balanced across `easy`, `medium`, and `hard`.
- After every batch, run:
  - `python3 -W error::SyntaxWarning -m py_compile` on all new/edited `.py` files
  - `engine.generate_questions(..., count=100, fresh=True)` uniqueness, difficulty spread, subtopic count, tag completeness, `mode=exam` phrasing, zero `**`, zero double signs (`+ -`, `- -`), zero `1e-5`, zero canonical distractor collisions, `>= 5` distractors
  - `diagrams="svg"` (`count=40`, `fresh=True`) valid XML + zero `NaN`
  - Spot-check real generated questions & memos against `curriculum_standards/grade<N>_<subject>_dbe.md`.

### 4. Stage 4 & Stage 5 — Registry, CI, Frontend, VM Deploy & Mirror Sync
1. Confirm `registry.get_catalog()` discovers all topics; update `_TOPIC_PREFIXES` only if adding a new subject prefix.
2. Update `.github/workflows/ci_verify.yml` topic totals and quality-gate samples.
3. Update grade fallback `<option>` lists in `frontend/docs.html`, `frontend/dashboard.html`, `frontend/playground.html`.
4. Deploy runtime files to `opc@92.4.156.244:/opt/dtech-question-api/`, run `sudo systemctl restart dtech-api`, verify live `/health`, `/v1/catalog`, and `/v1/demo?...&diagrams=svg`.
5. Mirror public files cleanly (`0` diff) to `/data/data/com.termux/files/home/quiz-/dtech_api/` (NEVER mirror `frontend/outreach.html` or its `/outreach` `_headers` blocks), push both repos, and confirm GitHub Actions CI passes.
