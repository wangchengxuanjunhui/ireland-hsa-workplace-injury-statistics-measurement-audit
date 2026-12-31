# 阶段6 Medycyna Pracy 转轨稿 v0.4 门 A 校样与门 C 机械检查记录（2027-01-01）
> Public repository copy: author-identifying tokens replaced with neutral placeholders.

目标刊：Medycyna Pracy ｜ 主稿：Manuscript_draft_v0.4_MP.md（316 行，54,022 字节，SHA-256 eca973fad2570ab999e93fd9f1ac334bbea67ec56d792f0370917c1fbda7b1b6，未改）
新版手册已读（2026-12-30）：按阶段 6 要求执行门 A 与门 C 检查。

## 一、门 A 校样与核验

- 校样脚本：`_src/round030_ireland/stage3/build_gate_a_proof_ie_v04_mp.py`（25,274 字节，SHA-256 0aef41b60f20468738919c1e0307617df13461f5b42796bd3fe2de7fb2fcaba7），由主稿生成 `GateA_proof_Manuscript_draft_v0.4_MP.docx`（459,165 字节，SHA-256 4d96b2608211279258968d58aa2134915c6562dc9dba0fc8349592df2ba6b50a）与 `.pdf`（568,166 字节，SHA-256 a295d544af0e7dfcfe5f66b873edc7ca8317ce50e6d507053ed5641e04910a5d，29 页），元数据 `gate_a_proof_mp_v04_meta.json`。
- 版式：A4 与 2.54 cm 边距，Times New Roman 12 磅正文双倍行距，8 磅三线表，连续行号 2 至 596，页脚 Page X of 29，6 个编号表（Table 1 至 Table 6）与 2 幅 600 dpi 图（第 28、29 页），一级标题 14 个。
- 独立核验脚本 `_src/round030_ireland/stage3/verify_gate_a_proof_mp_v04.py`（5,410 字节，SHA-256 32e8d3b5624e1781c5facd2386db328f06eb4f826dcbe42b8d1c08285068ecd4），34 项断言 0 失败（`verify_gate_a_proof_mp_v04_result.json`，380 字节，SHA-256 58eaa7247f03a5c107bf16c56b1f98a182bf393976b33210bbcbb238d109daff）：6 个表块 446 个单元格与 Markdown 逐格一致，2 幅内嵌图 SHA-256 与源 PNG 一致，29 页页脚齐全，第 28、29 页为图页，无作者身份串、无 Markdown 残留、无残留标记。
- 逐页目检：独立复核子代理用 read_image 看完 29/29 张页面图（覆盖 29/29 页，110 dpi），确认标题页正常无 # 号残留、正文与表注无乱码、Table 1 至 Table 6 完整单页未吞正文、图 1 与图 2 清晰完整、页脚齐全、无空白页与越界裁切、行号 2 至 596 连续。P0 阻断 0 项，P1 不阻断 3 项（第 23 至 25 页单表占页留白较大，第 28 至 29 页图下方留白，Table 2 个别分类名与 Table 3 一处合计式折行，均完整可读）。

## 二、门 C 机械检查

- `gate_text.py Manuscript_draft_v0.4_MP.md`：FAIL 0，WARN 0（退出码 0），输出 `_gateC_mp_v04_md.txt`。
- `gate_text.py GateA_proof_Manuscript_draft_v0.4_MP.docx`：FAIL 0，WARN 0（退出码 0），输出 `_gateC_mp_v04_docx.txt`。

## 三、状态与下一步

- 未改主稿 v0.4、v0.3 主稿与校样、投稿包_MedycynaPracy_v0.4、Cover Letter、Highlights、STROBE、补充表、冻结源、图件、公开仓库、投稿锁、投稿台账、期刊登记表与 B 车道文件。未投稿未上锁未推飞书。
- 下一步：写 v0.4 提交前检查记录，补第 3 家不同厂商门 B v0.4 复评与分歧裁决（不少于 3 家且 P0 清零），完成作者逐段核读 F1 后按 Medycyna Pracy 投稿入口提交。
