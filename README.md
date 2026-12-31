# Ireland HSA workplace injury and fatality statistics measurement audit, 2016-2025

Reproducible measurement audit of the Annual Review of Workplace Injuries, Illnesses and Fatalities published by Ireland's Health and Safety Authority (HSA), covering seven reviews from 2018-2019 to 2024-2025, the 5 January 2026 preliminary fatality release, the Central Statistics Office injury and illness table (CSO Table 3.2), CSO quarterly employment (QLF47) and Eurostat ESAW data. Repository state: manuscript v0.4, prepared for a Medycyna Pracy Original paper submission track.

## What the study does

- Reconstructs 29 derived CSV panels (1,148 rows, 68,116 bytes) from 21 frozen public sources (41,110,204 bytes) with 200 construction assertions and 90 independent verification checks, both with zero failures.
- Checks closure of the final HSA fatal and non-fatal tables (2024 and 2025), the fatal structure tables, the preliminary release and CSO Table 3.2.
- Quantifies first-reported-to-latest fatal and non-fatal revisions across seven editions and full-table overlap comparisons for three editions, including the 2025 preliminary-to-final change (58 to 63 deaths).
- Reconstructs 2016-2025 headline and worker rates, separates two 2024 employment denominators (2,776,400 fourth quarter and 2,757,400 annual mean), and examines the 2025 Table 3.6 All Workers discrepancy.
- Reports 13 of 91 exact-identity CSO Table 3.2 internal consistency checks failed in the 2024-2025 edition (three 100-person count differences within a plus or minus 150 rounding tolerance if counts are rounded to the nearest 100, seven outside), 32 changed cells and cross-edition rewrites, and compares three 2024 non-fatal sources (HSA 10,437; CSO LFS 18,100; Eurostat ESAW 22,029).
- Adds the v0.4 manuscript items: agriculture, forestry and fishing 27 deaths (42.86 percent; 20 self-employed, 74 percent), loss of control of a vehicle 13 deaths (20.63 percent), first-reported 2022 worker count 25 of 28, quarter 4 denominators for 2021-2025 from CSO QLF47, full fields for references 1, 21, 22 and 28, 2017 row moved to supplementary table S7, and clarified wording in Table 5.
- Contains 709 numeric reconciliation checks in `gates/stage3_v04_numbers_reconciliation.json`.

## Contents (98 files excluding the manifest)

- `data/panels/` 29 derived CSV panels.
- `data/derived/` stage 1 and stage 2 results, verification outputs, source manifests and stage 3 supplementary literature search record.
- `data/docs/` analysis plan, data dictionary, stage 2 results, number reconciliation, robustness and external comparison notes, stage 2 decision record.
- `figures/` 12 files: Figure 1 and Figure 2 at 600 dpi grayscale and 1200 dpi line versions in PNG and LZW TIFF, with source CSVs, captions and source metadata.
- `scripts/stage1/`, `scripts/stage2/`, `scripts/stage3/` 18 scripts: data check, panel construction, independent verification, figure, checklist v4, supplementary update, manuscript v0.4 builder, cover letter, package assembler and numeric reconciler.
- `docs/` 13 documents: STROBE checklist v4 (34 items, 33 reported, 1 not applicable, 97.1 percent coverage), supplementary tables S1-S7 (v0.4 header), numeric traceability v0.3, innovation assessment, Gate B v1 adversarial review, Gate B v0.3 partial review record, argument-chain self-check (v0.4), AI-use record (v0.4), journal selection note, claim-evidence outline, Gate B v1 adjudication record, and the v0.4 revision, proof and gate C records.
- `gates/` 7 files: numeric reconciliation v0.4 (709 checks), documentation gate outputs, quality gate report, correspondence-email check, limits check, Gate A proof verification and v0.4 build metadata.

## Reproduce

1. Read `data/derived/stage1_ie_source_manifest.json` and `data/derived/stage2_ie_source_manifest.json` for the 21 frozen source files and their SHA-256 hashes. Source documents are official publications available from the URLs recorded there and are not redistributed.
2. Run `python scripts/stage1/stage1_ie_data_check.py` with the frozen source files available.
3. Run `python scripts/stage2/build_ie_stage2_panels.py` and `python scripts/stage2/verify_ie_stage2.py` to rebuild and independently verify the 29 CSV panels (200 construction assertions and 90 independent checks).
4. Run `python scripts/stage3/make_figures_ie.py` to regenerate the two figures from the derived panels and `gates/` sources. Stage 3 build scripts (`make_mp_v04_manuscript.py`, `finalize_mp_v04.py`, `reconcile_mp_v04_numbers.py`) require the manuscript source Markdown and title page source, which are not redistributed here; they document the exact build and 709-check reconciliation steps used for the v0.4 submission track.

## Notes

- No individual-level or restricted data were used. All values are aggregate tables as printed in the frozen official documents.
- Source documents are not redistributed in this repository. Their official URLs and SHA-256 hashes are recorded in the source manifests.
- No manuscript copy, title page, cover letter or submission record is included here.
- Public copies of documents and scripts have author-identifying tokens removed or split.
