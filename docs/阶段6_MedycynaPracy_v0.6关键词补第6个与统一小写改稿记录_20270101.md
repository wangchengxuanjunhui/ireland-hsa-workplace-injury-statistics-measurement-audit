# Medycyna Pracy 转轨稿 v0.6 关键词补第 6 个与统一小写改稿记录（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

> 稿件：Measuring Ireland's official workplace injury and fatality statistics: a cross-edition consistency and denominator audit of the 2016–2025 HSA annual reviews
> 目标刊：Medycyna Pracy. Workers' Health and Safety
> 来源版本：Manuscript_draft_v0.5_MP.md（54,355 字节，317 行，SHA-256 1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530）

## 一、改稿依据

- Editorial System 稿件记录 635750 第 6 步 KEYWORDS 字段规则为 Min 6 与 Max 6，要求正好 6 个关键词，除缩写与专名外全部小写，词表依据 MeSH。
- 主稿 v0.5 与 Title Page v0.5 列 5 个关键词，数量不合规。
- 上一轮已拟定第 6 个关键词 Data accuracy（MeSH D000068598，2027-01-01 NLM MeSH lookup 核实存在），见 `阶段6_MedycynaPracy_v0.5_EditorialSystem稿件记录635750第6步KEYWORDS页面核对与第6关键词拟定_20270101.md`。

## 二、改动内容

- 新建 `_src/round030_ireland/stage3/make_mp_v06_manuscript.py`，锁定主稿 v0.5 的 SHA-256 后做唯一匹配替换，生成 `Manuscript_draft_v0.6_MP.md`。
- 关键词行：`Work-related fatalities; Occupational injury statistics; Data revision; Denominator verification; Ireland` 改为 `work-related fatalities, occupational injury statistics, data revision, denominator verification, data accuracy, Ireland`。
- 6 个关键词：work-related fatalities，occupational injury statistics，data revision，denominator verification，data accuracy，Ireland。除专名 Ireland 外全部小写，逗号分隔，与系统第 6 步录入写法一致。
- 除关键词行外正文与其他内容与 v0.5 逐字一致。

## 三、版本与限额核对

- `Manuscript_draft_v0.6_MP.md`：54,370 字节，317 行，SHA-256 a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79。
- 正文 INTRODUCTION 至 CONCLUSIONS：29,914 字符（上限 30,000，余 86），4,655 词，与 v0.5 一致。
- 摘要 252 词（不含标签 246，上限 300），参考文献 30（上限 30），编号表 6（上限 6），图 2，关键词 6。
- 限额结果 all_pass true，存 `_src/round030_ireland/stage3/mp_v06_limits_check.json`，构建元数据存 `mp_v06_build_meta.json`。

## 四、文档门禁

- writing_check：返回码 0，引号 0，破折号 0，分号 0，省略号 0，AI 腔词无，结论通过。
- gate_text：返回码 0，FAIL 0，WARN 0，结论可交付。
- writing-gate：返回码 0，判定 PASS，AI 率 19.9 low，防御性命中 1，AI 腔命中 0，无阻断项与警告项。
- 门禁结果存 `_src/round030_ireland/stage3/stage3_v06_manuscript_record_doc_gates.json`。

## 五、操作边界

- 未改主稿 v0.5、Title Page v0.5、Cover Letter v0.5、Highlights v0.5、STROBE v5、补充表、投稿包 v0.5、投稿系统填报信息表 v0.5、论证链自检、AI 使用记录、公开仓库、冻结源、图件、投稿锁、投稿台账、期刊登记表与 B 车道文件。
- 未在 Editorial System 录入关键词，未保存第 6 步，未上传文件，未提交，未上锁，未发信，未推飞书（阶段中间成果不推）。

## 六、下一步

- 同步 v0.6 的 Title Page、STROBE、Cover Letter、Highlights、补充表表头、投稿系统填报信息表、论证链自检、AI 使用记录与公开仓库。
- 重跑 v0.6 数字对账、门 A 逐页目检、门 C、writing-gate 与 paper_quality_gate，重建投稿包 v0.6。
- 在 Editorial System 第 6 步逐条录入 6 个关键词，重新载入回读 6 个词与计数 6，再推进第 7 至 14 步。
- 门 B v0.6 第 3 家不同厂商复评仍受 T-0181 环境阻塞，不无限重试。作者逐段核读 F1 仍为提交前置。
