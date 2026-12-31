# 阶段6：Medycyna Pracy v0.4 改稿（并入门B v0.3 的 F2–F8）与对账门禁记录 · 2027-01-01
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

- 主稿：`Manuscript_draft_v0.4_MP.md`（54,022 字节，53,416 字符，316 行，SHA-256 `eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6`），由 `_src/round030_ireland/stage3/make_mp_v04_manuscript.py` 对 v0.3 做 9 项唯一匹配替换生成，v0.3 主稿（SHA-256 `6155d427…`）未改。
- 并入的 DeepSeek 门B v0.3 P1 项：
  - F2 结果补农业自雇 20 例与占比 74%（源 `ie_fatal_2025_by_sector_status.csv`，Agriculture self_employed=20，total=27，20/27=74.07%）。
  - F3 结果补失控车辆触发 13 例与占比 20.63%（源 `ie_fatal_2025_trigger_sector.csv` 与补充表 S2.7，14/63=22.22%，13/63=20.63%）。
  - F4 讨论主发现限定 2022 年 ESAW 对应为首报工人数 25 of 28，2024 年为 29。
  - F5 补全参考文献字段：文献 1 改为在线 MLR 格式含 BLS URL 与出版月份 2013 Oct，文献 21 为 23(1):558，文献 22 为 10(1):13，文献 28 为 1(2):000510，来源 Crossref 与 OpenAlex 元数据。
  - F6 表 4 注补第四季度分母 2021 至 2025 来自 CSO QLF47 文献 15（源 `ie_cso_qlf47_quarterly_2021_2025.csv`）。
  - F7 结果 CSO 小节补 2017 行删除（源补充表 S7）。
  - F8 表 5 两格措辞改为 2022–2023 评审十年附录序列。
- 未并入：F1 作者逐段核读声明属提交前置待办，需作者本人核读确认后写入披露，本轮不代写。F9 字符限值已核。F10 摘要标签 Objectives 仍待官方指南原文核对。
- 同步文件：`Title_Page_MedycynaPracy_v0.4_IE.md` 正文字数改 4633 词与 29719 字符，`STROBE_checklist_en_v4_MP.md` 重锚新稿哈希与日期 2027-01-01，补充表 S1–S7 文件头改 v0.4，`strobe_ie_v04_meta.json` 与 `mp_v04_build_meta.json` 更新，`reconcile_mp_v04_numbers.py` 采用新稿与新 token。
- 对账：`reconcile_mp_v04_numbers.py` 17 组 709 项检查 709 通过 0 失败，输出 `stage3_v04_numbers_reconciliation_mp.json` 与 `stage3_v04_numbers_reconciliation.json`，`Numbers_traceability_stage3_v04_MP.md`。
- 限值：正文 29,719 字符（限 30,000，余 281），结构化摘要 252 词（限 300），6 编号表（限 6），2 图（限 5），30 条 Vancouver 文献含 4 条本刊自引（限 30），`mp_v04_limits_check.json` all_pass true。
- 门禁：主稿 writing_check 通过，gate_text FAIL 0 与 WARN 0，writing-gate 返回码 0，paper_quality_gate 100/100 PASS，check_correspondence_email PASS（含 v0.4 Title Page 明示 [corresponding email]），check_sole_author_scie PASS（扫描投稿包_MedycynaPracy_v0.3），结果存 `mp_v04_doc_gates.json`。Title Page v0.4 writing_check 通过。
- 未改：v0.3 主稿、投稿包_MedycynaPracy_v0.3、Cover Letter、Highlights、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未投稿未上锁未推飞书。
- 下一步：重建 v0.4 投稿包（主稿、Title Page、Highlights、STROBE v4、补充表、Cover Letter 同步 4633 词与 29719 字符），出 v0.4 门 A 校样并逐页目检与门 C，补第 3 家不同厂商门B v0.4 复评与分歧裁决（≥3 家不同厂商且 P0 清零），写投稿前检查记录并完成作者逐段核读 F1。
