# 阶段6 · Medycyna Pracy 转轨稿 v0.5 六项改稿落实与文档门禁（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、输入与锁定

- 时间 2027-01-01 08:15，本地文本改稿，不调用外部模型
- 主稿 Manuscript_draft_v0.4_MP.md，54,022 字节，SHA-256 eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6，改稿前后复核一致，未改
- 裁决依据 阶段6_MedycynaPracy_v0.4门B问题清单裁决与改稿候选_20270101.md，5,703 字节，SHA-256 f419fa0b0c90ea81e05521aad33e64beeb8592198b35a3d8d5136f5635a51185
- 改稿脚本 _src/round030_ireland/stage3/make_mp_v05_manuscript.py，6,212 字节，SHA-256 0531ae2467a942ed54caead3f772700b0eb6678ad23ddcd013dd7c34e5f141b8，读取 v0.4 后逐项唯一匹配替换，匹配数不为 1 即报错

## 二、产出与限额

- 工作稿 Manuscript_draft_v0.5_MP.md，54,355 字节，317 行，SHA-256 1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530
- 构建元数据 mp_v05_build_meta.json，3,566 字节，SHA-256 85bb5d30b71f4b150ae8b683c6fcbc4871690ce6e9235052387a2cd3bd56d68e
- 限额自检 mp_v05_limits_check.json，284 字节，SHA-256 73110faa0c08c8980acecc057db153acc19c23a1c312c6b5419ae77e2a45df79，all_pass true
- 正文 INTRODUCTION 至 CONCLUSIONS 共 29,914 字符（上限 30,000，余 86）与 4,655 词
- 摘要 252 词（上限 300），参考文献 30 条（上限 30），编号表 6（上限 6），图 2，关键词 5，全部限额通过

## 三、六项改稿逐条落实

1. F2（P1）：L19 将 employer reports to the HSA 改为 HSA-reported non-fatal injuries，并注明含 employer、self-employed 与 non-worker reports。Methods 定义句改为 injuries reported to the HSA by employers, self-employed persons and non-workers。L85 报告路径、L105 报告规则第 4 条与图 2 图注同步改为 HSA-reported non-fatal injuries。改后全文 employer reports 与 employer-reported 均为 0 次。
2. F3（P2）：Table 3 新增 Table 3.3, 19 NACE sections, 2024 闭合行，报告总数 36，分项合计 36，19/19 节闭合。2024 各节值与 Total 36 同补充表 S2.1（2024–2025 review Table 3.3 2024 列）及 S3.1（三版各 43 项检查共 129 项 0 失败）一致，L49 的 all 19 sections closed in 2025 and 2024 (Table 3) 有对应表行。
3. F4（P2）：Conclusions 的 Two exceptions were recorded 改为 Two summation exceptions were recorded，与 Table 3.6 All Workers 2.2 打印差异区分。
4. F5（P2）：Methods L39 改为 Across nine years (2016–2024) of CSO Table 3.2 (2016–2017 from the 2022–2023 review and 2018–2024 from the 2024–2025 review), 20 measures were compared，补明九年范围与两版来源。
5. F6（P2）：Table 5 的 2016 与 2017 两行 First reported 列由 not reported earlier 改为 n.a. (first published in 2022–2023 appendix)，与同行 Published note 列一致。改后全文 not reported earlier 为 0 次。
6. F7（P2）：L99 的 in the target journal [14] 改为 in Medycyna Pracy [14]。改后全文 target journal 为 0 次。

## 四、文档门禁

- writing_check：通过（破折号 0，分号 0，省略号 0，AI 腔词无）
- gate_text：可交付，FAIL 0 / WARN 0，退出码 0
- writing-gate：PASS，无阻断项无警告项，AI 率 19.9 low，防御性阻断 0（advisory 提示 limitation_marker 1 条，位于 Limitations 标题），AI 腔命中 0
- 结果存 _src/round030_ireland/stage3/stage3_v05_manuscript_record_doc_gates.json

## 五、边界与未改动

未改 v0.4 主稿（SHA-256 复核未变），未改 Title Page v0.4、Cover Letter v0.4、Highlights v0.4、STROBE v4、补充表 S1–S7、投稿包_MedycynaPracy_v0.4、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未创建 Editorial System 稿件记录，未上传文件，未投稿，未上锁，未发信，未推飞书。v0.5 为改稿工作稿，Title Page、STROBE、Cover Letter、投稿系统填报信息表、数字对账、门 A 校样与门 C 尚未按 v0.5 重建，对外冻结投稿包仍为 v0.4。

## 六、下一步

同步 v0.5 的 Title Page、STROBE 清单、Cover Letter 与投稿系统填报信息表，新建 v0.5 数字对账（正文 29,914 字符与 4,655 词、Table 3 新增 2024 行、Table 5 两行改述），重建 v0.5 投稿包并重过门 A 逐页与门 C。峰时（9 至 11 时）在 Editorial System 创建稿件记录并按 v0.5 填报信息表逐项回读字段。门 B v0.5 需第 3 家不同厂商复评（T-0181 环境阻塞，不无限重试）且 P0 清零，作者逐段核读 F1 仍为提交前置。
