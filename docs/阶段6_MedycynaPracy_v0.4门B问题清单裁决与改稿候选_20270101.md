# 阶段6 · Medycyna Pracy 转轨稿 v0.4 门 B 问题清单裁决与改稿候选（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、输入与锁定

- 时间 2027-01-01 08:11，本地整理，不调用外部模型
- 主稿 Manuscript_draft_v0.4_MP.md，SHA-256 eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6，复核前后一致，未改
- DeepSeek 对抗复评输出 gateB_mp_v04_deepseek_text.txt，SHA-256 e6973cf71218e6128983b9d603c87b54f527f579a68526927aa1f2c8d1984671
- 智谱复核复评输出 gateB_mp_v04_zhipu_text.txt，SHA-256 7da2835592849e1f38cde0c7897f213f6076d23e08b9be5456a74dde4fe60e71
- 复评记录 阶段6_MedycynaPracy_v0.4门B多厂商复评_20270101.md，SHA-256 b79c3a193be8ee78df3ce8e153c1ed1ce61704143523f7df876d7e06695f68f4
- 只按 v0.4 主稿原文逐条核对两家意见，不重跑模型，不改稿

## 二、P0 裁决（沿用复评记录）

1. DeepSeek F1，作者逐段核读声明未完成，属提交前作者待办，不是稿件文本缺陷，P0 未清零。
2. 智谱 1，要求摘要澄清审计范围，与 v0.3 复评同一项，摘要与 Objectives 已写明审计对象、版次与数据源，裁决不成立。

## 三、DeepSeek P1 与 P2 逐条裁决

| ID | 级别 | 意见要点 | v0.4 原文核对 | 裁决 | 改稿候选 |
|---|---|---|---|---|---|
| F2 | P1 | employer reports 标签与 Methods 定义不符 | L33 写明非致命伤含雇主、自雇与非工人申报，L19、L85、L105 与 L316 图注使用 employer reports 或 employer-reported | 采纳，第 1 项 | 改为 HSA-reported non-fatal injuries 并注明含雇主、自雇与非工人申报 |
| F3 | P2 | L49 写 all 19 sections closed in 2025 and 2024 (Table 3)，Table 3 仅列 2025 行 | L49 引 Table 3，L250 至 L255 仅 Table 3.3 2025 一行，L262 注释写三版各 43 项校验共 129 项 | 采纳，第 2 项 | Table 3 增 2024 行或把 L49 改引补充表 S7 |
| F4 | P2 | Two exceptions 易读作穷尽清单 | L117 写 Two exceptions were recorded，未与 L75 的 Table 3.6 All Workers 2.2 区分 | 采纳，第 3 项 | 改为 Two summation exceptions were recorded |
| F5 | P2 | L39 Across nine years of CSO Table 3.2, 20 measures were compared 年份与版次不明 | L39 原文未写年份区间，L79 写 2024–2025 版覆盖 2018–2024，补充表清单写明 2016–2017 取自 2022–2023 版 | 采纳，第 4 项 | 补明 2016–2024 九年与两版来源 |
| F6 | P2 | Table 5 的 2016 与 2017 行 not reported earlier 措辞易误读 | L285 与 L286 两行同列已写 2022–2023 appendix (first appearance) | 采纳，第 5 项 | 改为 n.a. (first published in 2022–2023 appendix) |
| F7 | P2 | L99 in the target journal [14] 自指 | L99 原文如此 | 采纳，第 6 项 | 改为 in Medycyna Pracy [14] |
| F8 | P2 | 文献 29 DOI 10.1177/0282423x251331330 待核 | Crossref 解析成功，de Jong J，Challenges and future directions for international and cross-cultural comparability，J Off Stat 2025，41(3):954-963，题名与卷期页一致 | 核实无误，不改 | 无 |

## 四、智谱 P1 与 P2 逐条裁决

| ID | 级别 | 意见要点 | v0.4 原文核对 | 裁决 |
|---|---|---|---|---|
| 2 | P1 | 引言新闻稿日期与初值需澄清 | L19 与 L29 已写 5 January 2026 press release 与 provisional as of 2 January 2026 | 不采纳，原文已明示 |
| 3 | P1 | 方法 2024–2025 审阅纳入主要材料需澄清 | L29 已写七份年度审阅、2018–2019 至 2024–2025、318 页与 40 页 2024–2025 版带最终数据 | 不采纳，原文已明示 |
| 4 | P1 | 结果 2025 总数修订与跨版变化需澄清 | L61、L63、L95、L105 已逐项列出 58 至 63 与 2019、2020、2022、2023 跨版变化 | 不采纳，原文已明示 |
| 5 | P1 | 讨论五条报告规则需澄清 | L105 已列五条规则并给出对应数值 | 不采纳，原文已明示 |
| 6 至 9 | P2 | 四句表达可再顺 | 均为泛化改写建议，未指出具体错误或歧义 | 不采纳，无具体缺陷 |

补充：智谱 Q2 称主表图无直接对照，与稿件 Table 4、Table 5 与 Figure 2B 实际列出的直接对照不符，不据此改稿，也不作为门 B 结论依据。

## 五、v0.5 改稿候选清单（6 项）

1. F2（P1），L19、L85、L105、L316 将 employer reports 与 employer-reported 改为 HSA-reported non-fatal injuries，并在首次出现处注明含雇主、自雇与非工人申报。
2. F3（P2），L49 与 Table 3 对应，Table 3 增 2024 年 Table 3.3 19 节闭合行，或把 L49 引注改为 Table 3 与补充表 S7。
3. F4（P2），L117 的 Two exceptions were recorded 改为 Two summation exceptions were recorded。
4. F5（P2），L39 补明 CSO Table 3.2 比较范围为 2016–2024 九年，2016–2017 取自 2022–2023 版，2018–2024 取自 2024–2025 版。
5. F6（P2），Table 5 的 2016 与 2017 两行 not reported earlier 改为 n.a. (first published in 2022–2023 appendix)。
6. F7（P2），L99 的 in the target journal [14] 改为 in Medycyna Pracy [14]。

## 六、边界与未改动

未改主稿 v0.4（哈希前后一致）、Title Page、Cover Letter、Highlights、STROBE v4、补充表、投稿包 v0.4、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未创建稿件记录，未上传文件，未投稿未上锁，未发信，未推飞书。

## 七、下一步

峰时（9 至 11 时）在 Editorial System 创建稿件记录，按投稿包 v0.4 与投稿系统填报信息表 v0.4 逐项回读字段。6 项改稿候选落到 v0.5 稿后需重过门 A、门 B、门 C 与数字对账。门 B 第 3 家不同厂商复评待 T-0181 环境恢复后补，作者逐段核读 F1 仍为提交前置。
