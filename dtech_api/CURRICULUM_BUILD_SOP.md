# D-TECH CAPS Curriculum Build & Upgrade SOP

This Standard Operating Procedure (SOP) defines the mandatory **6-stage batch process** for adding any new South African **DBE CAPS** grade/subject or upgrading an existing one in the D-TECH Question Generation API.

**Golden Rule:** Never start writing parametric generators from memory. Always audit the official Department of Basic Education (`education.gov.za`) curriculum documents first and save the verified specification into `curriculum_standards/grade<N>_<subject>_dbe.md` before writing a single generator line.

---

## Stage 0 — Official DBE Website Audit (`education.gov.za` FIRST)

Before building or upgrading any grade + subject, inspect the official DBE sources on `education.gov.za`:

1. **Fetch & Cross-Check Official DBE Sources:**
   - **CAPS Policy Statement** for the specific grade and subject (FET Grades 10–12).
   - **Latest Annual Teaching Plan (ATP)** showing Term 1–4 sequencing.
   - **Examination Guidelines / Paper 1 & Paper 2 Structure** (paper totals, mark weightings per topic, formula sheets, allowed calculator/non-calculator sections).
   - **Official DBE Cognitive Level Distribution** (e.g., for FET Mathematics: `20% Knowledge`, `35% Routine Procedures`, `30% Complex Procedures`, `15% Problem-Solving`).
   - **Official DBE Exemplars, Common Papers & Marking Guidelines (Memoranda)** to capture authentic examiner phrasing, notation, rounding conventions, and multi-step memo style.

2. **Save the Verified Spec to `curriculum_standards/grade<N>_<subject>_dbe.md`:**
   Every DBE standard file must contain:
   - **(a) Sources Verified:** Exact DBE documents/pages checked.
   - **(b) Paper Weightings & Term 1–4 ATP Mapping:** Map every API topic slug (`topic_id`) to `paper` (1 or 2), CAPS `term` (`1`–`4`), and official exam mark allocation.
   - **(c) Strict IN-SCOPE vs. OUT-OF-SCOPE Grade Boundary Guardrails:** Explicitly list concepts belonging to higher or lower grades that are **banned** from this grade's generators (preventing syllabus leakage).
   - **(d) DBE Cognitive-Level -> API Difficulty Calibration:**
     - `easy` (`300` items in bank): DBE Level 1 **Knowledge** + foundational Level 2 **Routine Procedures** (1–2 direct steps, recall, reading graphs/diagrams, standard formula substitution).
     - `medium` (`500` items in bank): Core DBE Level 2 **Routine Procedures** + entry Level 3 **Complex Procedures** (multi-step algebraic/geometric/numerical procedures, solving for unknowns, unit/context translations).
     - `hard` (`200` items in bank): Core DBE Level 3 **Complex Procedures** + Level 4 **Problem-Solving** (reverse/inverse problems, multi-concept synthesis, geometric reasoning chains, unfamiliar SA real-world modelling).
   - **(e) Official DBE Notation & Multi-Step Memo Standards:**
     - Coordinate pairs: `$(x; y)$` (semicolon separator, SA standard).
     - Rounding: Explicit DBE phrasing such as `"correct to TWO decimal places"` or `"without the use of a calculator"`.
     - Decimal/currency style: SA conventions (`R1 200` or `R1200`, consistent within prompt/options).
     - Multi-step memos: Show clear logical progression (`Step 1 -> Step 2 -> Final answer`) matching DBE marking-guideline ticks.
   - **(f) Exact-Data SVG Diagram Inventory:** Map visual topics to `dtech_diagrams.js` renderers and list any missing exact-labelled SVG builders to add before authoring generators.

---

## Stage 1 — Shared Builder, Exact-Data SVGs & In-Dev Staging Gate

1. **Create Shared Builder (`generators/grade<N>/<subject>/<prefix>_common.py`):**
   - Enforce `targets = {"easy": 300, "medium": 500, "hard": 200}` (`assert len(questions) == 1000` in `save()`).
   - Enforce `>= 6` distinct, canonically deduplicated distractors per question (`canonical_key` check preventing numeric/whitespace/LaTeX collisions).
   - Populate rich `tags` on every item:
     ```python
     "tags": {
         "grade": str(grade),
         "subject": subject_label,
         "paper": self.paper,
         "term": term,          # CAPS ATP Term 1-4 (int or None if span)
         "topic": self.topic_name,
         "subtopic": subtopic,
         "cognitive_level": cog, # Exact DBE CAPS level
         "difficulty": diff,
     }
     ```
   - Include shared sign/fraction/LaTeX formatting helpers (`fmt_num`, `fmt_coeff`, `fmt_linear`, `fmt_signed_const`, `fmt_bin`) so generators never emit `+ -3`, `- -2`, `1x`, `0x`, or raw `1e-5` notation.

2. **Add Missing Exact-Data SVG Renderers (`dtech_diagrams.js`):**
   - Build purpose-built SVG renderers where diagrams must reflect exact question values rather than generic placeholders.
   - Escape `&`, `<`, `>` in SVG text nodes (`&amp;`, `&lt;`, `&gt;`) and ensure zero `NaN`/`undefined` geometry.
   - Verify with `node -c dtech_diagrams.js` and `xml.etree.ElementTree.fromstring(...)` via `svg_renderer.render_diagrams_batch(...)`.
3. **Add New Grade/Subject to In-Dev Staging Gate (`registry.py`):**
   - Register the in-development grade in `INDEV_GRADES` (e.g., `INDEV_GRADES = frozenset({"10"})`) or `(grade, subject)` in `INDEV_GRADE_SUBJECTS` inside `registry.py`.
   - While staged as `in_dev`, public `/v1/catalog`, `/v1/questions`, `/v1/demo`, `/health`, and public frontend dropdowns completely hide it (returning `404` on direct public calls), so **you can deploy upgraded generators to the Oracle VM and sync immediately with `quiz-` without exposing unfinished topics to paying or demo users**.
   - Unlimited zero-quota previewing works exclusively via **Admin Key Console -> In-Dev Curriculum Lab** (`GET /v1/admin/indev/catalog`, `POST /v1/admin/indev/questions`, forwarding internal `X-Dtech-Indev: 1` behind `X-Admin-Secret` + `X-Gateway-Secret`).

---

## Stage 2 — Batch-by-Batch Generator Authoring (3–4 Topics per Batch)

Build generators in manageable batches (Paper 1 topics first, then Paper 2 topics), strictly following `curriculum_standards/grade<N>_<subject>_dbe.md`:

- **Archetype Depth:** Target **14–20 distinct parametric question archetypes per topic** across **4–10 subtopics** (including inverse problems, conceptual reasoning, DBE exam staples, and SA contexts) — exceeding Grade 12 depth.
- **Dual-Mode Balance (`diagrams=none` vs `diagrams=svg`):** For visual topics, attach optional illustrative diagrams to **~40–50%** of applicable items (`counter % 2 == 0`) while keeping the other half completely self-contained without a diagram (or providing text-equivalent setups). This guarantees balanced `easy` / `medium` / `hard` counts under **both** `diagrams=none` (default) and `diagrams=svg`.
- **Hard Quality Bans:**
  - Zero syllabus leakage from higher/lower grades.
  - Zero `"which of the following"` phrasing anywhere (all prompts must work in `mode="exam"`).
  - Zero raw Markdown `**bold**` in questions/options/memos.
  - Zero raw scientific notation (`1e-5`), zero double signs (`+ -`, `- -`), zero spoiler text in trailing parentheses on wrong options.
  - Zero Python `SyntaxWarning` (always escape LaTeX backslashes properly, e.g., `\\frac`, `\\theta`).

---

## Stage 3 — Automated Quality Gate & DBE Spot-Check Audit (Per Batch)

Run after **every** batch before moving to the next batch:

1. **Compile Check:**
   - `python3 -W error::SyntaxWarning -m py_compile` on `math*_common.py` and all batch scripts.
   - `node -c dtech_diagrams.js && node -c render_svg.js` if diagrams changed.
2. **Engine & Sanitizer Stress Test (per topic):**
   - `engine.generate_questions(grade, subject, topic, difficulty="mixed", mode="mcq", count=100, fresh=True)` returns **100/100 unique questions**, `easy >= 15`, `medium >= 30`, `hard >= 10`, `>= 4` subtopics, non-null `tags` with accurate `grade` and `term`.
   - `difficulty="easy"`, `"medium"`, `"hard"` each return **20/20** unique questions with matching difficulty tags.
   - `mode="exam"` returns **20/20** with zero `"which of the following"`.
   - Zero raw scientific notation, zero double signs, zero `**`, zero `sanitizer.canonical_choice_key` collisions, and `>= 5` distractors post-sanitization.
   - All visual topics pass `count=40, diagrams="svg", fresh=True` with valid `xml.etree.ElementTree.fromstring` parsing and zero `NaN`/`undefined`.
3. **Human/Agent DBE Spot-Check:**
   - Print and manually verify at least 2 `easy`, 2 `medium`, and 2 `hard` rendered questions + worked memos per topic against `curriculum_standards/grade<N>_<subject>_dbe.md` to confirm mathematical accuracy, step-by-step memo quality, and difficulty calibration.

---

## Stage 4 — Admin In-Dev Sign-Off, CI Gate & Public Promotion

1. **Test Freely in Admin In-Dev Curriculum Lab (`admin.html`):**
   - Open `https://quiz-api.dtech-services.co.za/admin`, authenticate, and test every `[IN-DEV]` topic in the **In-Dev Curriculum Lab** (`UNLIMITED • ZERO QUOTA`) across `easy`/`medium`/`hard`/`mixed`, `mcq` & `exam` modes, and `svg`/`none` diagrams before promoting publicly.
2. **Promote Publicly When Ready (`registry.py`):**
   - Remove the grade/subject from `INDEV_GRADES` / `INDEV_GRADE_SUBJECTS` in `registry.py`.
   - Confirm `registry.get_catalog()` discovers all promoted topics cleanly (`_TOPIC_PREFIXES` updated if a new subject prefix was introduced).
3. **Update CI Gate & Public Frontend:**
   - Update `.github/workflows/ci_verify.yml` expected `total_topics` and per-grade counts (`G10`, `G11`, `G12`), plus add representative topics to the CI sanitizer & SVG XML quality gate.
   - Add any newly promoted grade fallback `<option>` to `frontend/docs.html`, `frontend/dashboard.html`, and `frontend/playground.html`.
   - Update `frontend/index.html`, `frontend/pricing.html`, `README.md`, and `ROADMAP.md` copy when publicly launching a new grade.

---

## Stage 5 — Live Oracle VM Deploy, Mirror Sync & End-to-End Verification

1. **Deploy Backend to Oracle VM:**
   - Upload changed/new files via `scp -i ~/.ssh/oci_dtech.key` to `opc@92.4.156.244:/opt/dtech-question-api/`.
   - Restart service: `sudo systemctl restart dtech-api && sleep 2 && systemctl is-active dtech-api`.
2. **Verify Live Public Gateway Endpoints:**
   - `GET https://qapi.dtech-services.co.za/health` reflects the new `grades` and `total_topics`.
   - `GET https://qapi.dtech-services.co.za/v1/catalog?grade=<N>` lists every new topic cleanly.
   - Live `GET /v1/demo?...` and `diagrams=svg` smoke checks pass with `HTTP 200` and valid SVG XML.
3. **Mirror Sync & Push Both Repos:**
   - Sync all public changes to `/data/data/com.termux/files/home/quiz-/dtech_api/` with 0-diff parity.
   - **Privacy Rule:** NEVER copy `frontend/outreach.html` or its `/outreach` `X-Robots-Tag` entries in `frontend/_headers` to the public `quiz-` repo.
   - Commit and push `dtech-question-api` and `quiz-`, then confirm GitHub Actions **Verify API Engine & Registry** passes green.
