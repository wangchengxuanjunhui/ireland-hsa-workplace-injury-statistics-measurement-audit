# 阶段6 · Medycyna Pracy 转轨稿 v0.4 门 B 多厂商复评记录（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

## 一、复评配置

- 时间 2027-01-01 08:09 至 08:14，错峰时段（18:00 至次日 08:59）执行外部模型重活
- 主稿 Manuscript_draft_v0.4_MP.md，SHA-256 eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6
- 清单 STROBE_checklist_en_v4_MP.md，SHA-256 5ed96efdb04046d38c45beaacb501fa29d45f9d235312f37ed70a681915db15c
- 脚本 run_gateB_mp_v04.py，由 v0.3 脚本改造，锁定 v0.4 主稿与 STROBE v4 并更新版本说明为 v0.4
- prompt 规模：deepseek 67,480 字符，zhipu 67,532 字符，qwen_local 58,823 字符，元数据存 gateB_mp_v04_prompts_meta.json

## 二、两家有效厂商结果

| 厂商 | 角色 | 模型 | 结论 | P0 | P1 | P2 | Scope | 耗时 | 输出字符 |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | 对抗审稿 | deepseek-v4-pro | Major revision | 1 | 1 | 6 | clear fit | 322.7 s | 6,614 |
| 智谱 | 复核审稿 | glm-4-flash | Accept | 1 | 4 | 5 | clear fit | 21.2 s | 6,856 |

两家均完成四问（贡献一句话、与最笨合理基准比较、结论强度是否超证据、本刊 scope 与格式是否接收），finish_reason 均为 stop。原始输出 gateB_mp_v04_deepseek_raw.json（SHA-256 588733491d8ad641…）与 gateB_mp_v04_zhipu_raw.json（SHA-256 b4c4431218d59972…）。

## 三、分歧与 P0 裁决

1. DeepSeek 唯一 P0 为作者逐段核读声明 F1 未完成（Medycyna Pracy 指南要求作者逐段核读与 AI 使用披露）。裁决：该项属真实提交前置条件，但属作者待办，不是稿件文本可自行修补的缺陷，不代写作者核读声明。记为 P0 未清零，提交前必须由作者完成。
2. 智谱唯一 P0 为要求摘要澄清审计范围（Scope of audit）。裁决：与 v0.3 复评同一项，不成立。摘要与 Objectives 已写明审计对象为 2022–2023 与 2024–2025 两版报告、2026-01-05 初值、CSO 受伤与疾病表及四份先前评审各自计数、率与版次的重现性核对，范围表述已具体到数据源与版次，无需再改。
3. 两家有效厂商在 v0.4 主稿上均未提出数字矛盾、引用错配或未支撑因果主张类 P0，v0.3 的 DeepSeek P1 F2 至 F8 补救已在 v0.4 并入（农业自雇 20 of 27、失控车辆 13、2022 ESAW 首报 25 of 28、文献 1 与 21 与 22 与 28 补全、表 4 注 Q4 分母来源、2017 行移出至补充表 S7、表 5 两格措辞）。
4. 两家 P1 与 P2 清单逐条留待峰时改稿候选处理，不阻塞本记录，但提交前须逐项裁决并关闭。

## 四、第三家不同厂商仍受阻

- 本地 Ollama qwen2.5:3b（Alibaba Qwen 厂商）：prompt 58,823 字符约 18,966 tokens，首轮 num_ctx 16384 报超出上下文，升到 32768 后 llama-server 初始化 KV cache 分配 1,207,959,552 字节 out-of-memory 失败，错误原文记于 gateB_mp_v04_qwen_local_raw.json。属 T-0181 环境内存阻塞，不无限重试。
- SiliconFlow 密钥仍为 HTTP 401 code 30014（2027-01-01 记录），不重试。
- 结论：门 B v0.4 仅 2 家不同厂商有效，未达不少于 3 家不同厂商独立交叉验证与对抗门槛，不宣告门 B 通过。

## 五、边界与未改动

未改主稿 v0.4（SHA-256 eca973fad2570ab9… 前后一致）、Title Page、Cover Letter、Highlights、STROBE v4、补充表、投稿包 v0.4、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未注册新账号、未创建稿件记录、未上传文件、未投稿、未上锁、未推飞书。

## 六、核验

- 主稿与 STROBE 哈希复算一致
- 两家有效厂商均给出 VERDICT、P0_COUNT、P0_ITEMS、P1_COUNT、P2_COUNT、SCOPE_FIT
- 第三家失败原因已留档并记 T-0181，不再重试
- 记录本身过 writing_check、gate_text 与 writing-gate

## 七、下一步

峰时本地在 Editorial System 创建稿件记录并按投稿包 v0.4 与投稿系统填报信息表 v0.4 逐项回读字段，同时处理两家有效厂商的 P1 与 P2 清单形成峰时改稿候选。门 B 第三家不同厂商复评待 T-0181 环境恢复后补，作者逐段核读 F1 与作者核验仍为提交前置待办。
