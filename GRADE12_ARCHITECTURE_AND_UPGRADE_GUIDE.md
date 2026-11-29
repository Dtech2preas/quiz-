# Grade 12 Generator Architecture & Cross-Grade Upgrade Guide

## 1. Does Grade 12 Use Live Data from DBE Websites?
**No.** None of the Grade 12 generators or GitHub Actions workflows fetch live data from DBE (Department of Basic Education) websites.
- There are no HTTP clients (`requests`, `urllib`, `curl`, etc.) or web scrapers in `dataset/grade12/` or `.github/workflows/`.
- All 68 Grade 12 topic generators run **100% offline and deterministically/parametrically** in Python using standard library modules (`os`, `sys`, `random`, `math`, `json`, `time`).
- References to "DBE" in the dataset (e.g., `"Under SAICA and DBE CAPS guidelines..."`) are static curriculum-aligned text strings embedded in the generator templates.

---

## 2. The Grade 12 Flow: Down to the Atom

The Grade 12 system is a **4-stage automated pipeline** orchestrated by `.github/workflows/master_grade12_generator.yml`:

### Stage 1: Trigger & Subject Routing (`.github/workflows/master_grade12_generator.yml`)
- **Trigger:** Manual `workflow_dispatch` with a `subject` dropdown (`all`, `physical_sciences`, `mathematics`, `life_sciences`, `accounting`, `mathematical_literacy`, `technical_mathematics`, `technical_sciences`).
- **Environment:** `ubuntu-latest`, Python `3.10`, 5-minute timeout, `contents: write` permissions.
- **Routing:** Based on `$SUBJECT`, the workflow executes the corresponding Python generator scripts for each topic (68 topic scripts total across 7 subjects).

### Stage 2: Parametric Question Generation (Per-Topic `.py` Scripts)
Each topic has a standalone Python script (e.g., `dataset/grade12/physical_sciences/generators/generate_newtons_laws.py`, 979 lines). Internally, every generator follows a strict anatomy:

1. **Constants & Domain Data:**
   - Physical/mathematical constants (e.g., `g_earth = 9.8`, `G_const = 6.67e-11`, `M_earth = 5.98e24`, `R_earth = 6.38e6`).
   - Curated lists of realistic contexts (vehicles, sports equipment, chemical compounds, accounting scenarios) to vary surface wording.
2. **Quota & State Tracking:**
   - `targets = {"easy": 300, "medium": 500, "hard": 200}` (1,000 questions per topic).
   - `diff_counts = {"easy": 0, "medium": 0, "hard": 0}`
   - `seen_texts = set()` for exact-string deduplication.
3. **The `add_q(...)` Gatekeeper Function:**
   Every generated question must pass through `add_q(difficulty, subtopic, q_text, correct, wrongs, explanation, cognitive=None)`:
   - **Quota Check:** Rejects the question if `diff_counts[diff] >= targets[diff]`.
   - **Deduplication:** Strips whitespace and rejects if `q_clean in seen_texts`.
   - **Distractor Sanitization:**
     - Strips whitespace from all wrong answers.
     - Removes any wrong answer that matches `correct_answer`.
     - Applies domain-specific guards (e.g., preventing generic `"Frictional force"` from appearing as a distractor when static/kinetic friction is the answer).
     - Deduplicates wrong answers via `w_seen`.
     - **Minimum Pool Size:** Rejects the question if `len(clean_wrongs) < 6`. Caps the stored pool at `clean_wrongs[:8]`.
   - **Cognitive-Level Auto-Tagging:** Maps `easy -> Knowledge`, `medium -> Application`, `hard -> Analysis` (unless explicitly overridden).
   - **Deterministic ID Assignment:** Formats IDs sequentially, e.g., `PS12_P1_NL_0001`.
   - **Schema Construction:** Outputs a standardized JSON object:
     ```json
     {
       "id": "PS12_P1_NL_0001",
       "topic": "Newton's Laws and Gravitation",
       "subtopic": "...",
       "paper": "paper1",
       "difficulty": "easy",
       "question": "...",
       "correct_answer": "...",
       "wrong_answers_pool": ["...", "...", "...", "...", "...", "..."],
       "explanation": "...",
       "tags": {
         "grade": "12",
         "subject": "Physical Sciences",
         "paper": "paper1",
         "topic": "Newton's Laws and Gravitation",
         "subtopic": "...",
         "cognitive_level": "Knowledge",
         "difficulty": "easy"
       }
     }
     ```
4. **Tiered Generation Loops:**
   - **Easy (300):** Definitions, laws, units, direct single-step recall.
   - **Medium (500):** Standard CAPS-style multi-step calculations with randomized inputs and computed distractors (e.g., common sign errors, forgetting to square a radius, wrong unit conversions).
   - **Hard (200):** Multi-concept synthesis, systems of equations, ratios, and edge-case analysis.

### Stage 3: Strict 68-Topic Quality & Deduplication Audit
After all generators run, the workflow executes an inline Python audit across all `dataset/grade12/<subject>/paper*.json` files:
- Verifies `count == 1000`.
- Verifies `diffs == {'easy': 300, 'medium': 500, 'hard': 200}`.
- Verifies `bad_wrongs == 0` (every question has `>= 6` wrong answers).
- Verifies `corr_in_wrongs == 0` (correct answer never leaks into wrong answers).
- Verifies `dups == 0` (no duplicate question text within a topic).
- **Fail-Fast:** If any of the 68 files fails any check, `sys.exit(1)` aborts the workflow before deployment.

### Stage 4: Manifest Rebuild & Auto-Commit
- Runs `python build_manifest.py` to update `manifest.json` with the latest dataset metadata.
- Commits and pushes `dataset/grade12/` and `manifest.json` to `main` with `[skip ci]` if any files changed.

---

## 3. How to Upgrade All Other Grades to Grade 12 Caliber

### Current State of Other Grades
- **Grade 11:** Already has `master_grade11_generator.yml` with the same CI audit (42 topics, 1,000 Qs each). However, several topic scripts (e.g., `generate_physci11_energy_change.py`) are 15-line wrappers around `physci11_common.py` that only clean/re-index existing JSONs rather than generating questions parametrically.
- **Grades 6, 8, 10:** Static JSON files only; no `generators/` folders and no master CI workflows.

### Step-by-Step Upgrade Plan

#### 1. Standardize a Shared Generator Core (`core/generator_utils.py`)
Instead of copying `add_q(...)` into every single file (as Grade 12 currently does), extract a shared helper module:
- `QuestionBankBuilder(prefix, topic, paper, grade, subject)`
- Handles `targets = {"easy": 300, "medium": 500, "hard": 200}`, `seen_texts`, distractor sanitization, `>= 6` wrong-answer enforcement, cognitive-level tagging, and JSON serialization.

#### 2. Replace Grade 11 Pass-Through Wrappers with Parametric Generators
- Identify all Grade 11 scripts that only call `process_physci11_topic(...)` (like `generate_physci11_energy_change.py` and `generate_physci11_matter_materials.py`).
- Rewrite them as full parametric generators using `QuestionBankBuilder` with CAPS-aligned Grade 11 templates, randomized numerical parameters, and computed distractors.

#### 3. Build `generators/` for Grades 6, 8, and 10
- Create `dataset/grade<N>/<subject>/generators/` for each subject.
- Convert existing static JSONs into **seed templates** or **parametric generators** that produce 1,000 unique questions per topic (300 easy / 500 medium / 200 hard) with `>= 6` distractors.
- Ensure every question includes full `tags` (`grade`, `subject`, `paper`, `topic`, `subtopic`, `cognitive_level`, `difficulty`).

#### 4. Add Master CI Workflows for Grades 6, 8, and 10
- Clone `.github/workflows/master_grade12_generator.yml` into:
  - `.github/workflows/master_grade10_generator.yml`
  - `.github/workflows/master_grade8_generator.yml`
  - `.github/workflows/master_grade6_generator.yml`
- Point each workflow at its grade's subjects, topic count, and `dataset/grade<N>/` path, keeping the exact same strict audit, `build_manifest.py` step, and `[skip ci]` auto-commit.

---

## 4. Sourcing Real DBE Past-Paper Reference Data

When upgrading or authoring new generators for Grades 6, 8, 10, and 11, real DBE past papers can be used as reference material for question phrasing, mark allocation, and distractor patterns:

- **DBE Index Pages (Directly Accessible via HTTP `200 OK`):**
  - `https://www.education.gov.za/Curriculum/NationalSeniorCertificate(NSC)Examinations/NSCPastExaminationpapers.aspx`
  - `https://www.education.gov.za/Curriculum/NationalSeniorCertificate(NSC)Examinations/2026MayJuneExamPapers.aspx`
- **Direct PDF Viewing / Streaming (`LinkClick.aspx`):**
  - The pages use DotNetNuke `LinkClick.aspx` URLs (e.g., `https://www.education.gov.za/LinkClick.aspx?fileticket=HHBZaD5cadQ%3d&tabid=5956&portalid=0&mid=15148`).
  - These endpoints return `Content-Type: application/pdf` with `content-disposition: inline` (no login or CAPTCHA required).
  - Because they serve the PDF directly, a script can stream the PDF into memory (or a temporary `/tmp` file that is deleted right after text extraction) without permanently storing large PDFs in the repository or terminal workspace.

### Automated View-URL Fetcher (`scripts/fetch_dbe_papers.py`)
Use [scripts/fetch_dbe_papers.py](file:///data/data/com.termux/files/home/quiz-/scripts/fetch_dbe_papers.py) to crawl a DBE index page (or a specific year/term page) and extract **English-only** question paper and memo `LinkClick.aspx` view URLs (excluding Afrikaans):

```bash
# 1. List all year/term exam pages from the main DBE index
python3 scripts/fetch_dbe_papers.py --list-terms

# 2. Fetch all English papers & memos for a specific year/term page
python3 scripts/fetch_dbe_papers.py \
  --exam-url "https://www.education.gov.za/Curriculum/NationalSeniorCertificate(NSC)Examinations/2026MayJuneExamPapers.aspx"

# 3. Filter by term from the index URL and save to JSON
python3 scripts/fetch_dbe_papers.py --term "2026" --out dbe_2026_urls.json
```

> [!IMPORTANT]
> **Topic-to-Question-Number Mapping Required Before Ingestion:**
> Past-paper data is highly valuable, but **we must first map which question number belongs to which subject topic** before using it in any generator. DBE exam papers follow a predictable structure (e.g., Question 2 = Newton's Laws, Question 3 = Vertical Projectile Motion, etc.), so building a per-subject **Question Number -> Topic** mapping is a prerequisite before extracting or classifying questions from past papers.

---

## 5. DBE Site Map by Grade & Resource Type

Crawling `https://www.education.gov.za/Curriculum.aspx` reveals the following official DBE resource hubs, organized by phase and grade:

### A. Curriculum & Policy Statements (CAPS) — All Grades
| Phase | Grades Covered | URL |
| :--- | :--- | :--- |
| **Foundation Phase** | Grades R–3 | `https://www.education.gov.za/Curriculum/CurriculumAssessmentPolicyStatements(CAPS)/CAPSFoundation/tabid/571/Default.aspx` |
| **Intermediate Phase** | Grades 4–6 (**Grade 6**) | `https://www.education.gov.za/Curriculum/CurriculumAssessmentPolicyStatements(CAPS)/CAPSIntermediate/tabid/572/Default.aspx` |
| **Senior Phase** | Grades 7–9 (**Grade 8**) | `https://www.education.gov.za/Curriculum/CurriculumAssessmentPolicyStatements(CAPS)/CAPSSenior/tabid/573/Default.aspx` |
| **FET Phase** | Grades 10–12 (**Grades 10, 11, 12**) | `https://www.education.gov.za/Curriculum/CurriculumAssessmentPolicyStatements(CAPS)/CAPSFET/tabid/570/Default.aspx` |

### B. Study Guides, Workbooks & Textbooks
| Resource | Target Grades | What It's Good For | URL |
| :--- | :--- | :--- | :--- |
| **Mind the Gap Study Guides** | Grade 12 | Worked examples, definitions, exam tips | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/MindtheGapStudyGuides/tabid/670/Default.aspx` |
| **Grade 12 Examination Guidelines** | Grade 12 | Official exam structure & topic-by-question breakdown | `https://www.education.gov.za/2021Grade12ExamGuidelines.aspx` |
| **Siyavula Textbooks** | Grades 10–12 | Maths & Physical Sciences exercises & solutions | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/SiyavulaTextbooks/tabid/591/Default.aspx` |
| **State-Owned Textbooks (Gr 4–9)** | Grades 4–9 (**Grades 6 & 8**) | Official learner textbooks | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/DigitalContent/StateOwnedTextbooksGrade4TO9.aspx` |
| **Rainbow Workbooks (2025–2026)** | Grades R–9 (**Grades 6 & 8**) | Terms 1–4 structured learner worksheets | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/2026Workbooks1.aspx` (T1–2), `2026WorkbooksTerm3and4.aspx` (T3–4) |
| **DBE Digital Content** | All Grades | Multimedia & digital learning resources | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/DigitalContent.aspx` |
| **At the Crossroads Textbooks** | Grades 4–12 | Life Orientation & Life Skills | `https://www.education.gov.za/Curriculum/LearningandTeachingSupportMaterials(LTSM)/AttheCrossroadsTextbooks.aspx` |

### C. Past Exam Papers & National Assessments
| Resource | Target Grades | URL |
| :--- | :--- | :--- |
| **NSC Past Examination Papers** | Grade 12 | `https://www.education.gov.za/Curriculum/NationalSeniorCertificate(NSC)Examinations/NSCPastExaminationpapers.aspx` |
| **NSC Examinations Hub** | Grade 12 | `https://www.education.gov.za/Curriculum/NationalSeniorCertificate(NSC)Examinations/tabid/338/Default.aspx` |
| **Annual National Assessments (ANA)** | Grades 1–6 & 9 (**Grade 6**) | `https://www.education.gov.za/Curriculum/AnnualNationalAssessments(ANA)/tabid/569/Default.aspx` |
| **Practical Assessment Tasks (PATs)** | Grades 10–12 | `https://www.education.gov.za/Curriculum/PracticalAssessmentTasks.aspx` |
| **Amended Senior Certificate** | Adult / Grade 12 | `https://www.education.gov.za/Curriculum/AmendedSeniorCertificate/tabid/627/Default.aspx` |


---

## 7. Performance & Full-Subject Upgrade Standards

### A. < 60-Second Execution Target
When properly implemented, a full subject's generator suite should complete in **well under 60 seconds total** (typically **0.1–0.3s per topic**, or **< 5s** for an entire 10-topic subject like Grade 11 Physical Sciences):
- Use **100% in-memory Python stdlib** (`random`, `math`, `json`, `os`, `time`) with no external network calls.
- Use `seen_texts = set()` for $O(1)$ exact-string deduplication.
- Ensure `while diff_counts[diff] < targets[diff]:` loops always have enough parameter combinations or a deterministic index/context fallback so they never spin.

### B. Full-Subject Upgrade Checklist
When upgrading any subject (e.g., Grade 11 Physical Sciences), **every topic generator in that subject** must be brought to the same standard before moving on:
1. **No stub wrappers:** Replace any placeholder/wrapper scripts with full parametric generators.
2. **Strict `add_q(...)` gatekeeper:** Enforce `easy: 300`, `medium: 500`, `hard: 200` quotas, `seen_texts` deduplication, 6–8 unique distractors, and `Knowledge` / `Application` / `Analysis` cognitive tags.
3. **End-to-end verification:** Run all topic generators for the subject together and confirm total runtime is `< 60s` and every JSON outputs cleanly.
