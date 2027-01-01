# 阶段 6 记录：Medycyna Pracy v0.6 投稿系统填报信息表更新
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

- 时间：2027-01-01 09:25
- 事项：round-031 候选 3（P2，爱尔兰 HSA 工作场所伤亡统计 2016–2025 测量审计）Medycyna Pracy 转轨稿 v0.6 投稿系统填报信息表同步
- 本记录为阶段中间成果，未投稿、未上锁、未推飞书。

## 一、产出与锁定

- 新建 `_src/round030_ireland/stage3/build_submission_form_mp_v06.py`，锁定主稿 v0.6（SHA-256 a16da980476f9fd1d380b09d7527972c01eebf03f9bed9b10f73a70d55ef9c79，54,370 字节，317 行）与 Title Page v0.6、Cover Letter v0.6、Highlights v0.6、STROBE v6、补充表哈希，生成 `投稿系统填报信息表_MedycynaPracy_v0.6_20270101.md`（13,208 字节，SHA-256 f3f942b80f28f25c76b1aaf98efd06cd007d4ed015d0ddc0f36ba5f74560c806）。
- 写 `submission_form_mp_v06_build_meta.json`，记录 v0.6 文件哈希、投稿包字段与构建校验明细。

## 二、相对 v0.5 的字段更新

- 主稿与投稿包版本更新为 v0.6，投稿包 v0.6 共 16 文件 3,022,622 字节，上传清单 10 项逐一核对存在性、字节与 SHA-256。
- 关键词由 5 个改为 6 个并统一小写：work-related fatalities、occupational injury statistics、data revision、denominator verification、data accuracy、Ireland，与 Editorial System 第 6 步 Min 6 Max 6 规则一致。
- STROBE 更新为英文 v6（34 子项，Reported 33 与 N/A 1，覆盖 97.1%，锚点 138），校样 PDF 页数更新为 STROBE 4 页。
- 状态行、作者与通讯邮箱字段、推荐审稿人字段、待核项与本次未做项更新为当前实际：Editorial System 稿件记录 635750 已创建，第 1 至 9 步已保存并回读，第 10 至 14 步待填，公开仓库与论证链自检与 AI 使用记录与提交前检查记录仍为 v0.5 口径。

## 三、核验与文档门禁

- 构建校验全部通过，0 失败，含数字对账 710/710、限额 all_pass true、门 A 独立核验 PASS 34 项 0 失败与逐页目检 29/29 页 P0 0、投稿包核验 frozen 与 watch 与 blinded 为真、paper_quality_gate 100/100 PASS、通讯邮箱与单一作者门禁 PASS。
- 本表文档门禁：writing_check rc 0、gate_text rc 0、writing-gate rc 0，结果存 `submission_form_mp_v06_doc_gates.json`。

## 四、未改与未做

- 未改主稿 v0.6 与 v0.5 全部文件、Title Page、Cover Letter、Highlights、STROBE、补充表、投稿包 v0.6、投稿系统填报信息表 v0.5、公开仓库、冻结源、图件、投稿锁、投稿台账、期刊登记表与 B 车道文件。
- 未在 Editorial System 第 10 至 14 步填写或保存字段，未上传文件，未提交，未上锁，未发信，未推飞书。
