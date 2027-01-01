# 阶段6记录：Medycyna Pracy v0.6 门 A 校样逐页目检（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

- 稿件：`Manuscript_draft_v0.6_MP.md`，317 行，54,370 字节，SHA-256 `a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79`，复核未改。
- 校样：`GateA_proof_Manuscript_draft_v0.6_MP.pdf`，569,650 字节，29 页，SHA-256 `0a0c51aca4eb9146d50e2f7d084bd3088ef83ac7037f5a6f0a26af0a10486333`，页面图 29 张位于 `_src/round030_ireland/stage3/gate_a_pages_mp_v06/`。
- 目标刊：Medycyna Pracy. Workers' Health and Safety（SCIE，Clarivate Master Journal List 官方直读 2026-12-31，JCR 与中科院分区待核，ISSN 0465-5893，eISSN 2353-1339，波兰 Nofer Institute of Occupational Medicine），拟投 Original paper。
- 该记录涉及阶段 6，已读 `00_运行手册.md` 第十节、第十二节与 `论文逻辑与AI使用自检_20261230.md` 相关章节。新版手册已读（2026-12-30）。
- 依据上一轮下一步执行门 A v0.6 逐页目检。

## 一、逐页目检

- 独立复核子代理用 read_image 逐页看完 `page_01.png` 至 `page_29.png` 共 29 页，一页不漏，结论 PASS，P0 阻断 0 项，P1 不阻断 2 项。
- 8 项检查全部为真：标题无 Markdown 残留、Table 1 至 Table 6 完整三线表、Table 3 含 2024 年行 36/36 Closed、Table 5 的 2016 与 2017 行为 n.a. (first published in 2022–2023 appendix)、图 1 与图 2 在第 28 与 29 页清晰完整、29 页页脚 Page X of 29 齐全、无空白页与裁切溢出、第 2 页关键词 6 个小写且仅 Ireland 首字母大写。
- P1 两项：第 22 至 26 页表格与表注之间各有一个只显示行号的空行（第 529、537、543、552、563、570 行），属排版空段，不影响内容。第 29 页图 2 Panel A 纵轴 NACE 门类标签为缩短写法，完整名称见正文与 Table 2，非裁切截断。
- 第 1 页行号从 2 起无 1 号，全稿 2 至 600 连续无重复缺号，与 v0.5 一致。6 张三线表位于第 22 至 26 页，图 1 在 p28，图 2 在 p29。

## 二、结果文件与门禁

- 目检结果写 `_src/round030_ireland/stage3/gate_a_visual_mp_v06.json`。
- 本记录三门禁结果存 `stage3_v06_gate_a_visual_record_doc_gates.json`。

## 三、未改项与下一步

- 未改主稿 v0.6、Title Page v0.6、Cover Letter v0.6、Highlights v0.6、STROBE v6、补充表 v0.6、投稿包 v0.5、公开仓库、冻结源、图件、投稿锁、投稿台账、期刊登记表与 B 车道文件。未在 Editorial System 录入关键词，未上传，未提交，未上锁，未发信，未推飞书（阶段中间成果不推）。
- 下一步：重建投稿包 v0.6 并同步投稿系统填报信息表、论证链自检、AI 使用记录与公开仓库至 v0.6，随后在 Editorial System 第 6 步录入 6 个关键词并回读。门 B v0.6 第 3 家不同厂商复评仍受 T-0181 环境阻塞不无限重试，作者逐段核读 F1 仍为提交前置。
