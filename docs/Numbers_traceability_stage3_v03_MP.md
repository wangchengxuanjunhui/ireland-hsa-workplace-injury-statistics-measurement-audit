# Numbers traceability, stage 3 v0.3 (Medycyna Pracy)

Date: 31 December 2026. Reconciliation script: `_src/round030_ireland/stage3/reconcile_mp_v03_numbers.py`. Output: `stage3_v03_numbers_reconciliation_mp.json`.

## Frozen file identity

| File | Lines | Bytes | SHA-256 |
|---|---|---|---|
| Manuscript_draft_v0.3_MP.md | 316 | 53183 | 6155d4278eb327d3566996853e271e07b5f84e1107251af8f604e3d9da142b3f |
| Title_Page_MedycynaPracy_v0.3_IE.md | - | 2411 | f5a6f0f3f1b88dbfc3b579f2cb94909bdd4b9da7768b43aba870f51ff5da3014 |
| Highlights_MedycynaPracy_v0.3_IE.md | - | 364 | 4d8edb340dab56f58e150f6d4db8a0148eac9064ec18fb1f6fbedc94ef8f1f24 |
| STROBE_checklist_en_v3_MP.md | - | 8670 | 996ceabe98924c201270e4541149edd6dfced555a012608a850c8a6db85d1b68 |
| Supplementary_Tables_S1_S7_IE.md | - | 51797 | b9e293d2138654a038efeca80491a1747246b8ea261fa7f7330ce11bfb6cb068 |

## Structural limits

- Abstract 252 words with labels and 246 words without labels (limit 300). Structured labels Objectives, Material and Methods, Results, Conclusions are present.
- Body INTRODUCTION through CONCLUSIONS 29486 characters including spaces and 4597 words (limit 30000 characters).
- Keywords 5. Numbered tables 6. Figures 2. References 30 in Vancouver numbered style including 4 Medycyna Pracy self-citations (numbers 11 to 14). Supplementary tables S1 to S7.
- STROBE checklist 34 items with 33 Reported and 1 not applicable, 97.1 percent of all items and 100 percent of applicable items. Manuscript hash in strobe_ie_v03_meta.json matches the manuscript.
- Main text identity words 0 hits. Repository link blinded in the main manuscript and supplementary tables, supplied on the title page.

## Reconciliation result

709 checks, 709 passed, 0 failed. Groups below.

| Group | Checks | Pass | Fail |
|---|---|---|---|
| structure | 39 | 39 | 0 |
| abstract | 20 | 20 | 0 |
| table1 | 47 | 47 | 0 |
| table2 | 106 | 106 | 0 |
| table3 | 39 | 39 | 0 |
| table4 | 118 | 118 | 0 |
| table5 | 69 | 69 | 0 |
| table6 | 37 | 37 | 0 |
| external | 31 | 31 | 0 |
| narrative | 62 | 62 | 0 |
| references | 20 | 20 | 0 |
| figures | 9 | 9 | 0 |
| titlepage | 22 | 22 | 0 |
| highlights | 8 | 8 | 0 |
| strobe | 17 | 17 | 0 |
| supplementary | 54 | 54 | 0 |
| files | 11 | 11 | 0 |

Independent recomputations cover 2016 to 2025 fatal counts and rates from denominator panels, Table 1 differences and percentage changes, Table 2 sector shares and changes against stage 2 panels, Table 4 rates from annual-mean and fourth-quarter employment, Table 5 and Table 6 revision amounts and percentages, CSO Table 3.2 internal check counts and edition overlaps, Eurostat ESAW sequences and ratios, and all 30 in-text citation numbers. The maximum published headline rate deviation is 0.049 in 2016 (2.251 against 2.3). The 2020 non-fatal revision of 862 is 11.62 percent of 7,417 and 9.23 percent of 9,335. The 2024 worker rate of 1.1 is reproduced only by the annual mean of 2,757,400 and not by the fourth-quarter value of 2,776,400.

## Correction in this round

Title_Page_MedycynaPracy_v0.3_IE.md abstract word count corrected from 264 to 252. The earlier count included the Keywords line. mp_v03_build_meta.json updated to abstract_words 252, abstract_words_without_labels 246 and abstract_chars 1685. mp_v03_limits_check.json file hash for the title page updated. The manuscript text, figures, frozen sources, public repository and submission locks were not changed.
