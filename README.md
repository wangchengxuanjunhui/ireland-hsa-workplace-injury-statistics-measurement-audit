# Ireland HSA workplace injury and fatality statistics measurement audit, 2016-2025

Reproducible measurement audit of the Annual Review of Workplace Injuries, Illnesses and Fatalities published by Ireland's Health and Safety Authority (HSA), covering seven reviews from 2018-2019 to 2024-2025, the 5 January 2026 preliminary fatality release, the Central Statistics Office injury and illness table (CSO Table 3.2), CSO quarterly employment (QLF47) and Eurostat ESAW data.

## What the study does

- Reconstructs 29 derived CSV panels (1,148 rows, 68,116 bytes) from 21 frozen public sources (41,110,204 bytes) with 200 construction assertions and 90 independent verification checks, both with zero failures.
- Checks closure of the final HSA fatal and non-fatal tables (2024 and 2025), the fatal structure tables, the preliminary release and CSO Table 3.2.
- Quantifies first-reported-to-latest fatal and non-fatal revisions across seven editions and full-table overlap comparisons for three editions, including the 2025 preliminary-to-final change (58 to 63 deaths).
- Reconstructs 2016-2025 headline and worker rates, separates two 2024 employment denominators (2,776,400 fourth quarter and 2,757,400 annual mean), and examines the 2025 Table 3.6 All Workers discrepancy.
- Reports 13 of 91 exact-identity CSO Table 3.2 internal consistency checks failed in the 2024-2025 edition (three 100-person count differences within a plus or minus 150 rounding tolerance if counts are rounded to the nearest 100, seven outside), 32 changed cells and cross-edition rewrites, and compares three 2024 non-fatal sources (HSA 10,437; CSO LFS 18,100; Eurostat ESAW 22,029).
- Contains 937 numeric reconciliation checks in `gates/stage3_v02_numbers_reconciliation.json`.

## Contents (83 files excluding the manifest)

- `data/panels/` 29 derived CSV panels.
- `data/derived/` stage 1 and stage 2 results, verification outputs, source manifests and stage 3 supplementary literature search record.
- `data/docs/` analysis plan, data dictionary, stage 2 results, number reconciliation, robustness and external comparison notes, stage 2 decision record.
- `figures/` Figure 1 and Figure 2 at 600 dpi grayscale and 1200 dpi line versions in PNG and LZW TIFF, with source CSVs, captions and source metadata.
- `scripts/stage1/`, `scripts/stage2/`, `scripts/stage3/` data check, panel construction, independent verification, figure, checklist, supplementary update, manuscript builder and numeric reconciliation scripts.
- `docs/` STROBE checklist v2, supplementary tables S1-S7, numeric traceability v0.2, innovation assessment, Gate B v1 adversarial review, argument-chain self-check, AI-use record, journal selection note, claim-evidence outline and Gate B v1 adjudication record.
- `gates/` numeric reconciliation v0.2 (937 checks), documentation gate outputs, quality gate report and correspondence-email check.

## Reproduce

1. Read `data/derived/stage1_ie_source_manifest.json` and `data/derived/stage2_ie_source_manifest.json` for the 21 frozen source files and their SHA-256 hashes. Source documents are official publications available from the URLs recorded there and are not redistributed.
2. Run `python scripts/stage1/stage1_ie_data_check.py` with the frozen source files available.
3. Run `python scripts/stage2/build_ie_stage2_panels.py` and `python scripts/stage2/verify_ie_stage2.py` to rebuild and independently verify the 29 CSV panels (200 construction assertions and 90 independent checks).
4. Run `python scripts/stage3/make_figures_ie.py`, `python scripts/stage3/make_build_manuscript_ie_v02.py`, `python scripts/stage3/build_strobe_ie_v02.py`, `python scripts/stage3/update_supplementary_ie_v02.py`, `python scripts/stage3/make_numbers_traceability_ie_v02.py` and `python scripts/stage3/reconcile_ie_v02_numbers.py` to regenerate the figures, manuscript source, checklist, supplementary tables and 937 numeric checks.

## Notes

- No individual-level or restricted data were used. All values are aggregate tables as printed in the frozen official documents.
- Source documents are not redistributed in this repository. Their official URLs and SHA-256 hashes are recorded in the source manifests.
- No manuscript copy, title page, cover letter or submission record is included here.
- Official journal Author Guidelines were not retrievable on 31 December 2026 (HTTP 403); this is recorded in the project records.
