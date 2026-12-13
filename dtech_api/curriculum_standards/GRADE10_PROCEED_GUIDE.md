# Grade 10 Remaining Main Subjects — Master Back-to-Back Proceed Guide

This guide governs the complete back-to-back build of all remaining main **South African DBE CAPS Grade 10** subjects in `dtech-question-api` (following `CURRICULUM_BUILD_SOP.md`).

**Global Rules Across Every Section:**
1. **In-Dev Gating:** Keep `"10"` in `INDEV_GRADES` in `registry.py` until Jonas explicitly approves public release.
2. **Python 3.9 Compatibility (Oracle VM):** NEVER place backslashes (`\`) inside `{...}` f-string expressions. Always verify with VM `py_compile` + 3-Q `diagrams="svg"` smoke test.
3. **Strict `DTECH_STRICT_GEN=1` (`300/500/200`):** Every topic must pass standalone 1,000-Q builds with wide parameter spaces, `>= 4` archetypes/tier, `>= 4` subtopics, `>= 6` canonically unique distractors, and clean LaTeX/units. Delete untracked `.json` bank files before committing.
4. **Dual-Mode Self-Containment:** Every question must be 100% solvable with `diagrams="none"`, with exact-data SVGs attached to ~50% of visual items.
5. **Mirror 0-Diff:** Sync all public API files (`dtech_diagrams.js`, `registry.py`, `curriculum_standards/`, `generators/`, `scripts/`) into `/data/data/com.termux/files/home/quiz-/dtech_api/` and push both repos after each section.

---

## Section A: Grade 10 Life Sciences (8 Topics)
- **Exam Structure:** Paper 1 (150 marks, 2.5 hrs) & Paper 2 (150 marks, 2.5 hrs).
- **DBE Cognitive Taxonomy:** `Knowing Science` (40%), `Understanding Science` (25%), `Applying Scientific Knowledge` (20%), `Evaluating, Analysing & Synthesising` (15%).
- **Topics:**
  - Paper 1: `chemistry_of_life` (T1), `cells_basic_units_of_life` (T1), `cell_division_mitosis` (T1), `plant_animal_tissues_organs` (T2), `support_transport_plants_animals` (T2).
  - Paper 2: `transport_systems_mammals` (T3), `biosphere_ecosystems` (T3), `biodiversity_history_of_life` (T4).
- **SVGs:** `cell_organelle_diagram`, `heart_circulation_diagram`, `ecological_pyramid`.
- **Out-of-Scope Guardrails:** NO meiosis, NO DNA/protein synthesis, NO Mendelian genetics, NO photosynthesis/respiration biochemistry, NO nervous/endocrine/reproductive systems, NO natural selection/speciation.

---

## Section B: Grade 10 Mathematical Literacy (6 Topics)
- **Exam Structure:** Paper 1 (Finance ~60%, Data Handling ~35%, Probability ~5% — 150 marks, 3 hrs) & Paper 2 (Measurement ~55%, Maps & Plans ~40%, Probability ~5% — 150 marks, 3 hrs).
- **DBE Taxonomy Levels:** `Knowing` (30%), `Applying Routine Procedures` (30%), `Applying Multi-step Procedures` (20%), `Reasoning and Reflecting` (20%).
- **Topics:**
  - Paper 1: `numbers_tariffs_finance` (T1–T2), `income_tax_vat_interest` (T2–T3), `data_handling_statistics` (T3), `probability_contexts` (T4).
  - Paper 2: `measurement_conversions_perimeter_area_volume` (T2–T3), `maps_plans_scales` (T3–T4).
- **SVGs:** Reuse `tariff_break_even`, `floor_plan_scale`, `solid_3d_measurement`, `histogram_frequency`.
- **Out-of-Scope Guardrails:** NO compound interest formula $A=P(1+i)^n$ (Grade 10 uses year-by-year or simple interest), NO SARS tax brackets/rebates (Grade 11/12), NO box-and-whisker/quartiles/percentiles (Grade 11/12), NO BMI/growth charts (Grade 11/12), NO exchange-rate multi-leg arbitrage.

---

## Section C: Grade 10 Accounting (6 Topics)
- **Exam Structure:** Paper 1 (Financial Accounting — 150 marks, 2 hrs) & Paper 2 (Managerial, Reconciliations, VAT, Cost & Budgeting — 150 marks, 2 hrs).
- **DBE Cognitive Weighting:** `Lower Order` (30%), `Middle Order` (40%), `Higher Order` (30%).
- **Topics:**
  - Paper 1: `accounting_concepts_equation` (T1), `cash_credit_journals` (T1–T2), `general_ledger_trial_balance` (T1–T2), `year_end_adjustments_financial_statements` (T3).
  - Paper 2: `bank_reconciliation_salaries_wages` (T2), `vat_cost_budgeting_ethics` (T4).
- **SVGs:** Reuse `accounting_t_account`, `accounting_schedule`.
- **Out-of-Scope Guardrails:** NO Partnerships (Grade 11), NO Companies / Share Capital / Cash Flow Statement (Grade 12), NO Asset Disposal / Fixed Asset Note depreciation schedules beyond basic Grade 10, NO FIFO/Weighted Average inventory valuation (Grade 12), NO Age Analysis / Debtors/Creditors Reconciliation beyond basic Grade 10.

---

## Section D: Grade 10 Agricultural Sciences (6 Topics)
- **Exam Structure:** Paper 1 (150 marks, 2.5 hrs) & Paper 2 (150 marks, 2.5 hrs).
- **DBE Cognitive Weighting:** `Knowledge and Recall` (40%), `Comprehension and Application` (40%), `Analysis, Evaluation and Synthesis` (20%).
- **Topics:**
  - Paper 1: `agri_ecology` (T1), `agri_industry_economics` (T1–T2), `animal_studies` (T2–T3).
  - Paper 2: `soil_science_basic` (T3), `plant_studies_crops` (T3–T4), `optimal_resource_utilisation_cell_biology` (T4).
- **SVGs:** Reuse `soil_profile`, `soil_texture_triangle`, `cell_organelle_diagram`.
- **Out-of-Scope Guardrails:** NO soil chemistry/CEC/pH reclamation (Grade 11), NO animal nutrition digestibility/feed-flow (Grade 12), NO genetics/heritability/breeding systems (Grade 12), NO agricultural marketing/production economics curves (Grade 12).
