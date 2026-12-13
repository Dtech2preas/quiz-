# D-TECH CAPS Curriculum Build & Upgrade SOP

This Standard Operating Procedure (SOP) defines the mandatory **6-stage batch process** for adding any new South African **DBE CAPS** grade/subject or upgrading an existing one in the D-TECH Question Generation API.

**Golden Rule:** Never start writing parametric generators from memory. Always audit the official Department of Basic Education (`education.gov.za`) curriculum documents first and save the verified specification into `curriculum_standards/grade<N>_<subject>_dbe.md` before writing a single generator line.

---

## Stage 0 — Official DBE Website Audit (`education.gov.za` FIRST)

Before building or upgrading any grade + subject, inspect the official DBE sources on `education.gov.za`:

1. **Fetch & Cross-Check Official DBE Sources:**
   - **CAPS Policy Statement** for the specific grade and subject (GET/FET Grades 8–12).
   - **Latest Annual Teaching Plan (ATP)** showing Term 1–4 sequencing.
   - **Examination Guidelines / Paper 1 & Paper 2 Structure** (paper totals, mark weightings per topic, formula sheets, allowed calculator/non-calculator sections).
   - **Official DBE Cognitive Level Taxonomy & Weightings (Subject-Specific):**
     Record the exact taxonomy mandated for that subject rather than assuming another subject's levels. Examples:
     - **FET Mathematics:** `20% Knowledge`, `35% Routine Procedures`, `30% Complex Procedures`, `15% Problem-Solving`.
     - **Physical Sciences:** `15% Recall`, `35% Comprehension`, `40% Analysis & Application`, `10% Evaluation & Synthesis`.
     - **Life Sciences:** `40% Knowing`, `25% Understanding`, `20% Applying`, `15% Evaluating/Analysing/Synthesising`.
     - **Mathematical Literacy:** `30% Knowing`, `30% Routine Procedures`, `20% Multi-Step Procedures`, `20% Reasoning & Reflecting`.
     - **Accounting / Commerce:** `30% Basic/Knowledge`, `40% Routine/Application`, `30% Complex/Problem-Solving`.
   - **Official DBE Exemplars, Common Papers & Marking Guidelines (Memoranda)** to capture authentic examiner phrasing, notation, rounding conventions, and multi-step memo style.

2. **Save the Verified Spec to `curriculum_standards/grade<N>_<subject>_dbe.md`:**
   Every DBE standard file must contain:
   - **(a) Sources Verified:** Exact DBE documents/pages checked.
   - **(b) Paper Weightings & Term 1–4 ATP Mapping:** Map every API topic slug (`topic_id`) to `paper` (1 or 2), CAPS `term` (`1`–`4`), and official exam mark allocation.
   - **(c) Strict IN-SCOPE vs. OUT-OF-SCOPE Grade Boundary Guardrails:** Explicitly list concepts belonging to higher or lower grades that are **banned** from this grade's generators (preventing syllabus leakage).
   - **(d) Subject-Specific DBE Cognitive-Level -> API Difficulty Calibration:**
     - `easy` (`300` items in bank): Lower-order recall/knowledge + foundational routine procedures (1–2 direct steps, reading graphs/diagrams, standard formula substitution).
     - `medium` (`500` items in bank): Core routine/application procedures + entry complex/multi-step procedures (solving for unknowns, unit/context translations).
     - `hard` (`200` items in bank): Higher-order complex procedures + problem-solving/evaluation/synthesis (reverse/inverse problems, multi-concept synthesis, reasoning chains, unfamiliar SA real-world modelling).
   - **(e) Official DBE Notation & Multi-Step Memo Standards:**
     - Coordinate pairs: `$(x; y)$` (semicolon separator, SA standard).
     - Rounding: Explicit DBE phrasing such as `"correct to TWO decimal places"` or `"without the use of a calculator"`.
     - Decimal/currency style: SA conventions (`R1 200` or `R1200`, consistent within prompt/options).
     - Multi-step memos: Show clear logical progression (`Step 1: ... Step 2: ... Answer: ...`) matching DBE marking-guideline ticks.
   - **(f) Exact-Data SVG Diagram Inventory:** Map visual topics to `dtech_diagrams.js` renderers and list any missing exact-labelled SVG builders to add before authoring generators.

---

## Stage 1 — Shared Builder, Exact-Data SVGs, Audit Harness & In-Dev Gate

1. **Create Shared Archetype Bank (`generators/grade<N>/<subject>/<prefix>_common.py`):**
   - Follow the archetype-bank pattern (`Math10Bank`-style in `generators/grade10/mathematics/math10_common.py`):
     - Honour the engine's lazy `DTECH_TARGET_COUNT` / `DTECH_TARGET_DIFFICULTY` hints so small API pulls stay fast, while enforcing `targets = {"easy": 300, "medium": 500, "hard": 200}` (`if not self.lazy: assert self.counts == self.targets`) during standalone full-bank builds.
     - Parameterise `ALLOWED_LEVELS` per difficulty using the subject's exact DBE cognitive taxonomy from Stage 0.
     - Support `DTECH_STRICT_GEN=1` to raise immediately on formatting/LaTeX/distractor violations during development.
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
           "cognitive_level": cog, # Exact subject-specific DBE CAPS level
           "difficulty": diff,
           "archetype": arc.name,
       }
       ```
     - Include shared sign/fraction/LaTeX formatting helpers (`fmt_num`, `fmt_coeff`, `fmt_linear`, `fmt_signed_const`, `fmt_bin`, `coord`, `memo`) so generators never emit `+ -3`, `- -2`, `1x`, `0x`, `(x, y)` comma coordinates, or raw `1e-5` notation.

2. **Add Missing Exact-Data SVG Renderers (`dtech_diagrams.js`):**
   - Build purpose-built SVG renderers where diagrams must reflect exact question values rather than generic placeholders.
   - Escape `&`, `<`, `>` in SVG text nodes (`&amp;`, `&lt;`, `&gt;`) and ensure zero `NaN`/`undefined` geometry.
   - Verify with `node -c dtech_diagrams.js` and `xml.etree.ElementTree.fromstring(...)` via `svg_renderer.render_diagrams_batch(...)`.

3. **Create Dedicated Per-Subject Audit Script (`scripts/audit_grade<N>_<subject>.py`):**
   - Encode `EXPECTED_TERMS`, `DBE_LEVELS`, `LEAKAGE` regexes (checked across question, correct answer, explanation, AND all distractors), `BAD_PATTERNS` (`which of the following`, `**`, `1e-5`, double signs, `1x`/`0x`, comma coordinates, `NaN`/`undefined`/`None`, unbalanced/nested `$...$`), difficulty spread, subtopic count, and `ET.fromstring` SVG XML validation.

4. **Add New Grade/Subject to In-Dev Staging Gate (`registry.py`):**
   - Register the in-development grade in `INDEV_GRADES` (e.g., `INDEV_GRADES = frozenset({"10"})`) or `(grade, subject)` in `INDEV_GRADE_SUBJECTS` inside `registry.py`.
   - While staged as `in_dev`, public `/v1/catalog`, `/v1/questions`, `/v1/demo`, `/health`, and public frontend dropdowns completely hide it (returning `404` on direct public calls), so **you can deploy upgraded generators to the Oracle VM and sync immediately with `quiz-` without exposing unfinished topics to paying or demo users**.
   - Unlimited zero-quota previewing works exclusively via **Admin Key Console -> In-Dev Curriculum Lab** (`GET /v1/admin/indev/catalog`, `POST /v1/admin/indev/questions`, forwarding internal `X-Dtech-Indev: 1` behind `X-Admin-Secret` + `X-Gateway-Secret`).

---

## Stage 2 — Batch-by-Batch Generator Authoring (3–5 Topics per Batch)

Build generators in manageable batches (Paper 1 topics first, then Paper 2 topics), strictly following `curriculum_standards/grade<N>_<subject>_dbe.md`:

- **Archetype Depth & Parameter-Space Rule:** Every difficulty tier (`easy`, `medium`, `hard`) MUST have `>= 4` archetypes (`12–20` archetypes total per topic across `4–10+` subtopics), and each archetype must have a wide parameter space (`>= 100+` unique combinations) so standalone `300/500/200` builds never exhaust archetypes.
- **Dual-Mode Balance & Self-Containment (`diagrams=none` vs `diagrams=svg`):** For visual topics, attach optional illustrative diagrams to **~50%** of visual items (`_visual_toggle` in bank) while keeping **every** question 100% self-contained and solvable without its diagram when `diagrams=none`.
- **Hard Quality & Compatibility Bans:**
  - Zero syllabus leakage from higher/lower grades (in questions, answers, memos, OR distractors).
  - Zero `"which of the following"` phrasing anywhere (all prompts must work in `mode="exam"`).
  - Zero raw Markdown `**bold**` in questions/options/memos.
  - Zero raw scientific notation (`1e-5`), zero double signs (`+ -`, `- -`), zero `1x`/`0x`, zero `$$`, zero spoiler text in trailing parentheses on wrong options.
  - Zero Python `SyntaxWarning` (always escape LaTeX backslashes properly, e.g., `\\frac`, `\\theta`).
  - **Python 3.9 Compatibility (Oracle VM):** NEVER place backslashes (`\`) inside `{...}` expressions in f-strings (e.g., avoid `f"{m(f'\\frac{1}{2}')}"` or `f"{'\\cdot' if ...}"`). Assign LaTeX substrings to local variables before interpolating into an f-string.

---

## Stage 3 — Automated Quality Gate & DBE Spot-Check Audit (Per Batch)

Run after **every** batch before moving to the next batch:

1. **Compile Check:**
   - `python3 -W error::SyntaxWarning -m py_compile` on `<prefix>_common.py` and all batch scripts.
   - `node -c dtech_diagrams.js && node -c render_svg.js` if diagrams changed.
2. **Strict Standalone Full-Bank Build (`300 / 500 / 200`):**
   - Run `DTECH_STRICT_GEN=1 python3 generators/grade<N>/<subject>/generate_<topic>.py` for every topic in the batch and confirm exact `300 / 500 / 200` (`1000` Qs) with zero exhaustion and zero format errors.
   - Remove any untracked generated `paper*_*.json` bank files before `git commit` if `.json` banks are not tracked in git.
3. **Automated Audit Script (`scripts/audit_grade<N>_<subject>.py`):**
   - Run `python3 scripts/audit_grade<N>_<subject>.py --show-hits --samples 1` across the batch (and across all topics once all batches finish) and require **100% PASS**:
     - `100/100` unique questions, `easy >= 15`, `medium >= 30`, `hard >= 10`, `>= 4` subtopics, valid subject DBE cognitive levels, accurate `term` tags.
     - `20/20` per difficulty (`easy`, `medium`, `hard`), `20/20` `mode="exam"`, zero leakage/formatting hits, `>= 5` distractors post-sanitization, and valid `ET.fromstring` SVG XML (`diagrams="svg"`, `count=40`).
4. **Human/Agent DBE Spot-Check:**
   - Review rendered samples and worked memos against `curriculum_standards/grade<N>_<subject>_dbe.md` to confirm mathematical/scientific accuracy, step-by-step memo quality, and difficulty calibration.

---

## Stage 4 — Admin In-Dev Sign-Off, CI Gate & Public Promotion

1. **Test Freely in Admin In-Dev Curriculum Lab (`admin.html`):**
   - Open `https://quiz-api.dtech-services.co.za/admin`, authenticate, and test every `[IN-DEV]` topic in the **In-Dev Curriculum Lab** (`UNLIMITED • ZERO QUOTA`, MathJax-rendered cards, Download JSON, up to `1,000` questions; `diagrams=svg` up to `100`) across `easy`/`medium`/`hard`/`mixed`, `mcq` & `exam` modes, and `svg`/`none` diagrams before promoting publicly.
2. **Promote Publicly When Ready (`registry.py`):**
   - Remove the grade/subject from `INDEV_GRADES` / `INDEV_GRADE_SUBJECTS` in `registry.py`.
   - Confirm `registry.get_catalog()` discovers all promoted topics cleanly (`_TOPIC_PREFIXES` updated if a new subject prefix was introduced).
3. **Update CI Gate & Public Frontend:**
   - Update `.github/workflows/ci_verify.yml` expected `total_topics` and per-grade counts, plus add representative topics to the CI sanitizer & SVG XML quality gate.
   - Add any newly promoted grade fallback `<option>` to `frontend/docs.html`, `frontend/dashboard.html`, and `frontend/playground.html`.
   - Update `frontend/index.html`, `frontend/pricing.html`, `README.md`, and `ROADMAP.md` copy when publicly launching a new grade.

---

## Stage 5 — Oracle VM Deploy, Mirror Sync & End-to-End Verification

1. **Deploy Backend to Oracle VM:**
   - Upload changed/new files via `scp -i ~/.ssh/oci_dtech.key` to `opc@92.4.156.244:/opt/dtech-question-api/`.
   - Restart service: `sudo systemctl restart dtech-api && sleep 2 && systemctl is-active dtech-api`.
   - **Mandatory VM Python 3.9 Verification:** Run `python3 -m py_compile` on the uploaded generators and execute a 3-question `diagrams="svg"` Python smoke test across all new topics **directly on the Oracle VM** (`ET.fromstring` on any `diagram_svg`).
   - Check local VM health on port `8080`: `curl -s http://127.0.0.1:8080/health` (must keep `in_dev` grades hidden during staging, and expose them only after Stage 4 promotion).
2. **Verify Live Public Gateway Endpoints (After Stage 4 Promotion):**
   - `GET https://qapi.dtech-services.co.za/health` reflects the new `grades` and `total_topics`.
   - `GET https://qapi.dtech-services.co.za/v1/catalog?grade=<N>` lists every new topic cleanly.
   - Live `GET /v1/demo?...` and `diagrams=svg` smoke checks pass with `HTTP 200` and valid SVG XML.
3. **Mirror Sync & Push Both Repos:**
   - Sync all public changes to `/data/data/com.termux/files/home/quiz-/dtech_api/` with 0-diff parity (`diff -q` / `diff -rq`).
   - **Privacy Rule:** NEVER copy `frontend/outreach.html` or its `/outreach` `X-Robots-Tag` entries in `frontend/_headers` to the public `quiz-` repo, and NEVER touch `/data/data/com.termux/files/home/quiz-/admin.html`.
   - Commit and push `dtech-question-api` (`git push origin main`) and `quiz-` (`git push origin main || (git pull --rebase origin main && git push origin main)`), then confirm GitHub Actions **Verify API Engine & Registry** passes green.
