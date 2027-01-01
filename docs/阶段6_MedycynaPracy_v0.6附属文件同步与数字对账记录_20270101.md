# 阶段 6 · Medycyna Pracy v0.6 附属文件同步与数字对账记录
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

日期：2027-01-01

## 一、任务

主稿已由 v0.5 改为 v0.6，关键词由 5 个增补为 6 个并统一小写，以符合 Editorial System 第 6 步 Min 6 与 Max 6 的字段规则。该步骤把 v0.6 的关键词口径同步到附属文件，并重跑数字对账与文档门禁。

## 二、v0.6 文件与哈希

- Manuscript_draft_v0.6_MP.md：54370 字节，SHA-256 a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79
- Title_Page_MedycynaPracy_v0.6_IE.md：2467 字节，SHA-256 0834de0f0fba0a5a6c2fe97d2f9fca321ba9ff286b36f4d0000c354a8d7b137f
- STROBE_checklist_en_v6_MP.md：8667 字节，SHA-256 c070caa5c08c39b839e93702171e8c028942dd871bae6759327dc6d45df5e6ff
- Cover_Letter_MedycynaPracy_v0.6_IE.md：5659 字节，SHA-256 3714710e96e1b5f2647f729ba824df4353c198979e93d0969527109df718cc11
- Highlights_MedycynaPracy_v0.6_IE.md：367 字节，SHA-256 84651addcb642b2b5f2d68c236e033af9117078df37479c7a90ffdbeebf5ea39
- Supplementary_Tables_S1_S7_IE.md：51795 字节，SHA-256 111cc6ceb5ae143c995c9d6e0464dc160b8ee16166e47c8e7ad312c7aff55fa1

主稿 v0.6 共 317 行，正文 29,914 字符与 4,655 词，摘要 252 词，6 个编号表，2 幅图，30 条参考文献，关键词 6 个。主稿 v0.6 与 v0.5 仅关键词行不同。

## 三、同步内容

1. Title Page v0.6：关键词行改为 6 个小写关键词并以分号分隔，专名 Ireland 保留首字母。其余字段与 v0.5 逐字相同。
2. STROBE v6：表头主稿文件名与行数 317 与 SHA-256 前缀 a16da980 同步到 v0.6，第 1b 项措辞由 five keywords 改为 six keywords。
3. STROBE 元数据：strobe_ie_v06_meta.json 记录主稿 v0.6 哈希与行数以及 STROBE v6 哈希，34 项中 Reported 33 与 N/A 1，覆盖 97.1%。
4. Supplementary Tables S1 至 S7：表头同行文件由 Manuscript_draft_v0.5_MP.md 改为 Manuscript_draft_v0.6_MP.md，数据与数值未改。
5. Cover Letter v0.6 与 Highlights v0.6：按 v0.5 原文复制为 v0.6，正文词数与字符数与 v0.6 主稿一致。
6. 数字对账脚本 reconcile_mp_v06_numbers.py：由 v0.5 版本派生，关键词计数检查由 5 改为 6，关键词分隔符按主稿逗号解析，同步主稿与附属文件名与哈希。

## 四、数字对账

python reconcile_mp_v06_numbers.py 输出 TOTAL 710 PASS 710 FAIL 0。17 组检查全部通过，覆盖结构、摘要、表 1 至表 6、外部对照、叙述数字、参考文献、图、Title Page、Highlights、STROBE、补充表与文件存在性。

对账过程发现并修正一处元数据口径：mp_v06_build_meta.json 的 chars 字段由去除加粗标记后的 53,709 改为全文 53,749，使与对账脚本的字符检查口径一致。修正后对账 710 项全部通过，修正后元数据 SHA-256 为 b8040d3f9f15a5f6369a9a294ab8e330804ccbe9cca434eea0ef5c73f08b7a56。

## 五、文档门禁

6 个 v0.6 文件（主稿、Title Page、STROBE、Cover Letter、Highlights、补充表）均通过 writing_check（返回码 0）、gate_text（FAIL 0 与 WARN 0）、writing-gate（PASS）。主稿 writing-gate AI 率 19.9 low，防御性命中 1，AI 腔命中 0。Title Page AI 率 25.9 low。STROBE AI 率 12.5 low，防御性命中 2 为表格既有措辞，判定 PASS。Cover Letter AI 率 9.9 low。Highlights 为短文本，AI 率 12.2 仅供参考不作判定。补充表 AI 率 52.3 low。结果存 stage3_v06_ancillaries_doc_gates.json。

## 六、冻结边界

主稿 v0.5 SHA-256 1e458d11 与 Title Page v0.5、STROBE v5 均未改。投稿包 v0.5 内副本未改。公开仓库 v0.5 未改。投稿锁与投稿台账未改。未在 Editorial System 录入关键词，未上传，未提交，未发信，未推飞书。

## 七、下一步

重建 v0.6 门 A 校样与门 C 与 paper_quality_gate 与投稿包 v0.6，同步投稿系统填报信息表与论证链自检与 AI 使用记录与公开仓库，随后在 Editorial System 第 6 步录入 6 个关键词并回读，再推进第 7 至第 14 步。门 B v0.6 第 3 家不同厂商复评仍受 T-0181 环境阻塞不无限重试，作者逐段核读 F1 仍为提交前置。
