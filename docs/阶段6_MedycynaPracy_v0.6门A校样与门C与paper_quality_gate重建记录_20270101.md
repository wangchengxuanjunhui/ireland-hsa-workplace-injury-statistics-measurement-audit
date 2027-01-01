# 阶段6记录：Medycyna Pracy v0.6 门 A 校样与门 C 与 paper_quality_gate 重建（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

- 稿件：`Manuscript_draft_v0.6_MP.md`，317 行，54,370 字节，SHA-256 `a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79`，复核未改。
- 目标刊：Medycyna Pracy. Workers' Health and Safety（SCIE，Clarivate Master Journal List 官方直读 2026-12-31，JCR 与中科院分区待核，ISSN 0465-5893，eISSN 2353-1339，波兰 Nofer Institute of Occupational Medicine），拟投 Original paper。
- 该记录涉及阶段 6，已读 `00_运行手册.md` 第十节、第十二节与 `论文逻辑与AI使用自检_20261230.md` 相关章节。新版手册已读（2026-12-30）。
- 依据上一轮下一步重建 v0.6 门 A 校样、门 C 与 paper_quality_gate。

## 一、门 A 校样重建

- 新建 `_src/round030_ireland/stage3/build_gate_a_proof_ie_v06_mp.py`，沿用 v0.5 版式（A4、2.54 cm 边距、Times New Roman 12 pt、正文与参考文献双倍行距、表格单倍、连续行号、页脚 Page X of 29、两图内嵌），仅替换版本与源哈希。
- 锁定主稿 v0.6 后生成 `GateA_proof_Manuscript_draft_v0.6_MP.docx`（459,247 字节，SHA-256 `6b98c8bff76a671d4f32d5afd8fd6b23ab4c15b969ac485b6b64e74293be07bd`）与 `GateA_proof_Manuscript_draft_v0.6_MP.pdf`（569,650 字节，29 页，SHA-256 `0a0c51aca4eb9146d50e2f7d084bd3088ef83ac7037f5a6f0a26af0a10486333`）。
- 元数据 `gate_a_proof_mp_v06_meta.json`（8,207 字节，SHA-256 `b7721ae938d7149ec81bf91c75a185b245aaf7211528e020b579b2987e69aad0`）：Word 转 PDF 29 页，非空段落 116，表 6，行号 token 706，文本 43 项与缺项 22 项全部通过，源文件前后未变。

## 二、独立校验与页面渲染

- 新建 `verify_gate_a_proof_mp_v06.py` 并运行，34 项检查 0 失败，判定 PASS，写 `verify_gate_a_proof_mp_v06_result.json`（380 字节，SHA-256 `ebae2e68c6e396b2aeb31d01beb86620507671441dadb0256c448862cb346c8a`）。核对内容：源哈希未变，6 张 Markdown 表与 DOCX 表 450 单元格逐格一致，2 张内嵌图哈希等于源 PNG，PDF 29 页页脚 Page X of 29 齐全，图在第 28 与 29 页，身份词与 Markdown 残留均为 0。
- 新建 `render_gate_a_pages_mp_v06.py` 并运行：110 dpi 渲染 29 页与 15 张对开图至 `gate_a_pages_mp_v06/`，清单 `gate_a_pages_inventory_mp_v06.json`（12,278 字节，SHA-256 `cb37cb29152c8dd6ce31f3b9c69233368b4eacc9bc3d5244eef622537175ea0b`）。页面逐页目检待下一轮。

## 三、门 C 与质量门禁

- 门 C `gate_text.py` 对主稿 v0.6 与校样 DOCX 均 FAIL 0 与 WARN 0，结论为可交付。
- `paper_quality_gate.py` 对阶段 3 目录：创新性 40/40，学术性 30/30，论文质量 30/30，总分 100/100，结论 PASS，全部通过。
- `check_correspondence_email.py` 与 `check_sole_author_scie.py` PASS（单一作者 [author]，通讯邮箱 [corresponding email]，单一作者扫描包为投稿包 v0.5，v0.6 投稿包待建）。
- 门禁结果汇总写 `mp_v06_proof_gates.json`。

## 四、未改项与下一步

- 未改主稿 v0.6、v0.5 全部文件、Title Page v0.6、STROBE v6、Cover Letter v0.6、Highlights v0.6、补充表 v0.6、投稿包 v0.5、公开仓库、冻结源、图件、投稿锁、投稿台账、期刊登记表与 B 车道文件。未在 Editorial System 录入关键词，未上传，未提交，未上锁，未发信，未推飞书（阶段中间成果不推）。
- 下一步：门 A v0.6 页面逐页目检，重建投稿包 v0.6 并同步投稿系统填报信息表、论证链自检、AI 使用记录与公开仓库至 v0.6，随后在 Editorial System 第 6 步录入 6 个关键词并回读。门 B v0.6 第 3 家不同厂商复评仍受 T-0181 环境阻塞不无限重试，作者逐段核读 F1 仍为提交前置。
