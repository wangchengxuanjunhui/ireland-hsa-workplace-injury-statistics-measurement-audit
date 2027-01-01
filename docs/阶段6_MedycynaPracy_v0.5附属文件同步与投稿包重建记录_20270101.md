# 阶段6 Medycyna Pracy v0.5 附属文件同步、数字对账与投稿包重建记录（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、范围

- 主稿 v0.5 已在前轮生成并冻结（`Manuscript_draft_v0.5_MP.md`，317 行，54,355 字节，SHA-256 `1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530`）。同步附属文件并重建投稿包。
- 已读 `00_运行手册.md` 第十节与第十二节要点与 `论文逻辑与AI使用自检_20261230.md` 章节要点，按新版手册执行。

## 二、附属文件同步

- `Title_Page_MedycynaPracy_v0.5_IE.md`：由 v0.4 同步，正文词数与字符数改为 4,655 words / 29,914 characters including spaces，其余字段与 v0.4 一致，SHA-256 `872effa9f056d39f617ad82afc2b4362f69ec84074d19a34333bb387d0fe1868`。
- `STROBE_checklist_en_v5_MP.md`：表头改为 Manuscript_draft_v0.5_MP.md（317 行，SHA-256 `1e458d11...`，日期 1 January 2027），34 项、33 Reported、1 N/A、97.1%，SHA-256 `8a5b13f5f4692a616ad356744d143f2b08c1b041c6f2f772a6b4c08f4ed00ae0`。
- `Supplementary_Tables_S1_S7_IE.md`：配套表头改为 Manuscript_draft_v0.5_MP.md，表体未改，SHA-256 `f39c8a24b4eb9a0b53fd14adb74fd36a285fbf1b046cb14d5f4039bb3415142d`。
- `Cover_Letter_MedycynaPracy_v0.5_IE.md`：正文词数与字符数同步为 4,655 words / 29,914 characters，running title 由 35 字符更正为 39 字符，非致命伤表述改为 HSA-reported non-fatal injuries，SHA-256 `3714710e96e1b5f2647f729ba824df4353c198979e93d0969527109df718cc11`。
- `Highlights_MedycynaPracy_v0.5_IE.md`：内容沿用 v0.4，SHA-256 `84651addcb642b2b5f2d68c236e033af9117078df37479c7a90ffdbeebf5ea39`。
- `strobe_ie_v05_meta.json` 与 `mp_v05_build_meta.json` 已写入 v0.5 主稿哈希、行数、字节数与版本字段。

## 三、数字对账

- `reconcile_mp_v05_numbers.py` 共 17 组 710 项检查，710 通过，0 失败。结果存 `stage3_v05_numbers_reconciliation_mp.json` 与 `stage3_v05_numbers_reconciliation.json`。
- 正文 29,914 字符（上限 30,000，余 86），4,655 词，摘要 252 词（含标签），关键词 5，编号表 6（上限 6），图 2（上限 5），文献 30（上限 30，含本刊自引 4）。
- 对账脚本按 v0.5 两项改动更新检查：Table 3 增补 2024 年 19 节闭合行后闭合行由 11 行改为 12 行。Table 5 的 2016 与 2017 年首次报告列改为 n.a. (first published in 2022–2023 appendix)。
- v0.4 对账结果从公开仓库 v0.4 压缩包复位，保持 709 项 709 通过 0 失败，v0.4 主稿与投稿包未改。

## 四、门 A 与门 C

- 门 A 校样 `GateA_proof_Manuscript_draft_v0.5_MP.docx` 与 `.pdf` 共 29 页。`verify_gate_a_proof_mp_v05.py` 核验 34 项 0 失败 PASS：6 张表 450 个单元格与 Markdown 逐格一致，2 张内嵌图哈希与源 PNG 一致，29 页页码 Page X of 29 齐全，第 28 与 29 页为图页，无身份词、无 Markdown 残留。
- 页面图已渲染到 `_src/round030_ireland/stage3/gate_a_pages_mp_v05`（29 页，15 组对开），逐页目检留待下一轮完成。
- 门 C：`gate_text.py` 对主稿 v0.5 Markdown 与投稿包主稿 DOCX 均 FAIL 0，WARN 0。
- 文档门禁：主稿 v0.5、Title Page v0.5、Highlights v0.5、Cover Letter v0.5、STROBE v5 的 writing_check 通过，gate_text FAIL 0 与 WARN 0，writing-gate 通过，防御性命中 0，AI 腔命中 0。结果存 `mp_v05_gates.json`。
- `paper_quality_gate.py` 100/100 PASS，`check_correspondence_email.py` PASS（18 文件明示通讯邮箱 [corresponding email]），`check_sole_author_scie.py` PASS（投稿包 v0.5 六件 DOCX，单一作者 2 件，通讯邮箱 2 件）。

## 五、投稿包 v0.5

- `投稿包_MedycynaPracy_v0.5` 共 16 个文件，3,023,173 字节。主稿 PDF 24 页，Title Page 2 页，Cover Letter 3 页，Highlights 1 页，STROBE 5 页，补充表 28 页。
- `submission_pkg_mp_v05_verify.json`：frozen_unchanged true，watch_v03_unchanged true，blinded_docs_zero_hits true。主稿盲审稿、STROBE v5、补充表、Highlights 四件盲审文件身份词 0 命中。
- 未改主稿 v0.5，未改 v0.4 主稿与 v0.4 投稿包，未注册账号、未上传、未提交、未上锁、未推飞书。

## 六、待办与下一步

- 门 B v0.5 第 3 家不同厂商独立复评仍受环境阻碍（看板 T-0181），按不无限重试处理，待环境恢复后补做并复评 P0 清零。
- 作者逐段校读 F1 与 Editorial System 字段回读为提交前置待办。
- 下一步做 v0.5 检查记录与投稿系统填报信息表同步，门 A 页面逐页目检，随后在 Editorial System 创建稿件记录并逐项回读字段。
