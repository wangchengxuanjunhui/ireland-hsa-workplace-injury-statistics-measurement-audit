# 阶段6 · Medycyna Pracy 转轨稿 v0.5 论证链自检与 AI 使用记录同步（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、输入与锁定

- 时间 2027-01-01 08:38，本地文本同步，不调用外部模型
- 主稿 Manuscript_draft_v0.5_MP.md，54,355 字节，317 行，SHA-256 1e458d1129f89e97e576ad54b03f33c155201167072bc45274a7beeec98b5530，同步前后复核一致，未改
- 六项修订关键词只读核对：HSA-reported non-fatal injuries 4 处，Two summation exceptions 1 处，n.a. (first published in 2022–2023 appendix) 2 处，in Medycyna Pracy [14] 1 处，Across nine years (2016–2024) of CSO Table 3.2 1 处，Table 3.3 13 处，DECLARATION OF GENERATIVE AI USE 1 处。旧措辞 employer reports、employer-reported、not reported earlier、target journal 均 0 处
- 同步脚本 _src/round030_ireland/stage3/sync_chain_ai_records_mp_v05.py，读取两文件唯一匹配断言后追加 v0.5 节

## 二、产出与哈希

- 论证链自检.md 新增 `## v0.5 门 B v0.4 六项改稿落实与论证链核对（2027-01-01）` 节，v0.4 版 55,732 字节 9910e7ba8f12e72a323a7c1521870084acf05b9812d67dd4daaabdd8b996dd80 已备份至 _src/round030_ireland/stage3/论证链自检_v04_backup_20270101.md，同步后 150 行，59,512 字节，SHA-256 64f8b564d9212e1c9395e76322708fcbf7177b3f2c32a94c8b69614d3c786256
- AI使用记录.md 新增 `## v0.5 修订、投稿包与阶段 6 记录同步（2027-01-01）` 节，v0.4 版 20,376 字节 a32cd8f9734eb3e829eb7775676bfdfdb042443c97fa26683f12cb53ec5da5e3 已备份至 _src/round030_ireland/stage3/AI使用记录_v04_backup_20270101.md，同步后 63 行，23,243 字节，SHA-256 0c1a916f73cced6c3d9c7d281184092d59126043b1272f6a0499154c6b129fe2
- 元数据 _src/round030_ireland/stage3/chain_ai_records_mp_v05_meta.json，SHA-256 dacb8f5740b5be58dd24acea275353efe646b02bbf436036b69e81a460ad8dff

## 三、同步内容

1. 论证链自检 v0.5 节：版本与哈希，F2 至 F7 六项改稿逐条落实，核心结论与证据核对（Table 3 新增 2024 年 19 节合计闭合行与补充表 S2.1 与 S3.1 一致，主结论与 v0.4 相同），不利与阴性结果，对账 710/710 与全部门禁结果，门 B v0.5 有效厂商 2 家未达 3 家门槛未宣告 P0 清零，待办四项。
2. AI使用记录 v0.5 节：四行工具表（v0.5 六项改稿与对账，v0.5 附属文件与投稿包与阶段 6 记录，门 B v0.3 至 v0.5 复评，论证链自检与 AI 使用记录 v0.5 同步），披露声明（DECLARATION OF GENERATIVE AI USE 句在 v0.5 未改），责任（作者逐段核读仍为否，为提交前置待办）。

## 四、文档门禁

- 论证链自检.md：writing_check 通过（引号 0 对，破折号 0，分号 0，省略号 0，AI 腔词无），gate_text FAIL 0 与 WARN 0，writing-gate PASS_WITH_WARN，AI 率 48.3 low，阻断 0，advisory 4 处为既有 Limitations 标题与相关表述
- AI使用记录.md：writing_check 通过，gate_text FAIL 0 与 WARN 0，writing-gate PASS，AI 率 56.5 low，无阻断项无警告项
- 首次同步触发 writing_check 与 writing-gate 各 1 项，改写措辞并重跑，上述三门禁均通过

## 五、边界与未改动

未改主稿 v0.5、Title Page v0.5、Cover Letter v0.5、Highlights v0.5、STROBE v5、补充表、投稿包_MedycynaPracy_v0.5、v0.4 文件、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未创建 Editorial System 稿件记录，未上传文件，未投稿，未上锁，未发信，未推飞书。

## 六、下一步

公开仓库 v0.5 同步与匿名回读一致。峰时（9 至 11 时）在 Editorial System 创建稿件记录并按投稿包 v0.5 与投稿系统填报信息表逐项回读字段，目标通讯邮箱 [corresponding email]。门 B v0.5 第 3 家不同厂商复评受 T-0181 环境阻塞不无限重试。作者逐段核读 F1 仍为提交前置。
