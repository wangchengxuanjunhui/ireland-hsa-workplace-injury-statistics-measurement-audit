# 阶段6 Medycyna Pracy v0.6 投稿包重建与文档门禁记录（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、范围

- 主稿 v0.6 已在前轮生成并冻结（`Manuscript_draft_v0.6_MP.md`，317 行，54,370 字节，SHA-256 `a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79`），关键词由 5 个改为 6 个并统一小写，其余正文与数据未改。
- 已读 `00_运行手册.md` 第十节与第十二节要点与 `论文逻辑与AI使用自检_20261230.md` 章节要点，按新版手册执行。

## 二、附属文件哈希

- Title Page v0.6：`0834de0f0fba0a5a6c2fe97d2f9fca321ba9ff286b36f4d0000c354a8d7b137f`（2,467 字节）。
- STROBE v6：`c070caa5c08c39b839e93702171e8c028942dd871bae6759327dc6d45df5e6ff`（8,667 字节）。
- Cover Letter v0.6：`3714710e96e1b5f2647f729ba824df4353c198979e93d0969527109df718cc11`（5,659 字节）。
- Highlights v0.6：`84651addcb642b2b5f2d68c236e033af9117078df37479c7a90ffdbeebf5ea39`（367 字节）。
- 补充表 S1–S7：`111cc6ceb5ae143c995c9d6e0464dc160b8ee16166e47c8e7ad312c7aff55fa1`（51,795 字节）。

## 三、投稿包 v0.6

- 新建 `make_submission_package_mp_v06.py`，由 v0.5 打包脚本迁移，更新版本号、冻结哈希、STROBE v6 文件名与关键词计数 6，并增加 v0.5 冻结文件监视。
- `投稿包_MedycynaPracy_v0.6` 共 16 个文件，3,022,622 字节。主稿盲审稿 DOCX 459,225 字节、PDF 24 页，Title Page 2 页，Cover Letter 3 页，Highlights 1 页，STROBE v6 4 页，补充表 28 页。
- `UPLOAD_MANIFEST.json` 4,816 字节，版本 v0.6，metrics 中 keywords 为 6，待办列 gate B v0.6、v0.6 检查记录、v0.6 投稿系统填报信息表、v0.6 论证链自检与 AI 使用记录、v0.6 公开仓库同步与作者逐段核读 F1。
- `submission_pkg_mp_v06_verify.json`：frozen_unchanged 为 true，watch_v03_unchanged 为 true，watch_v05_unchanged 为 true，blinded_docs_zero_hits 为 true，source_unchanged 为 true，表 6、图 2，四件盲审文件身份词 0 命中。

## 四、门禁

- `gate_text.py`：主稿 v0.6、Title Page v0.6、Highlights v0.6、Cover Letter v0.6、STROBE v6、投稿包主稿 DOCX 与 Cover Letter DOCX 均 FAIL 0、WARN 0。
- `writing_check.py`：6 份 Markdown 全部通过（引号 0、破折号 0、分号 0、省略号 0、AI 腔词无）。两件 DOCX 按 UTF-8 文本读取报编码错，该口径不适用 DOCX，由 writing-gate 与 gate_text 覆盖。
- `writing-gate.py`：7 份均 PASS，防御性命中 0，AI 腔命中 0。
- `paper_quality_gate.py` 得分 100/100 PASS（创新性 40/40、学术性 30/30、论文质量 30/30）。
- `check_correspondence_email.py` PASS（24 个文件明示通讯邮箱 [corresponding email]）。`check_sole_author_scie.py` PASS（投稿包 v0.6 六件 DOCX，单一作者 2 件，通讯邮箱 2 件）。
- 结果存 `mp_v06_gates.json`。

## 五、未改动与边界

- 未改主稿 v0.6、v0.5 主稿与投稿包、Title Page、Cover Letter、Highlights、STROBE v6、补充表、公开仓库、冻结源、图件、投稿锁、投稿台账、期刊登记表与 B 车道文件。
- 未在 Editorial System 录入关键词，未上传、未提交、未上锁、未发信、未推飞书（阶段中间成果不推）。

## 六、待办与下一步

- 峰时（9 至 11 时）在 Editorial System 稿件记录 635750 第 6 步录入 6 个关键词并回读，随后推进第 7 至第 14 步。
- 同步投稿系统填报信息表、论证链自检、AI 使用记录、提交前检查记录与公开仓库至 v0.6。
- 门 B v0.6 第 3 家不同厂商复评仍受 T-0181 环境阻塞，按不无限重试处理。作者逐段核读 F1 为提交前置。
