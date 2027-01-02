# 长程对话记忆大作业数据

## 1. 数据内容

本目录包含实验数据、字段说明和预测文件模板。测评脚本与基线示例位于课程发布包的其他目录；课程不提供模型或 API。

- `long_dialogue/`：4 个长对话案例。`CASE_D01`、`CASE_D02` 为开发集；`CASE_T01`、`CASE_T02` 为评测集。
- 每个案例的 `initial_sessions.jsonl` 是第一阶段历史，`update_sessions.jsonl` 是随后按时间到达的新会话。
- `*_questions.jsonl` 给出问题。`checkpoint=initial` 的问题在只处理初始历史后回答；`checkpoint=final` 的问题在继续处理更新会话后回答。
- `dev_answers.jsonl` 和 `test_answers.jsonl` 分别提供开发集、评测集的答案和证据，只能在生成预测后交给测评脚本使用。预测程序不得读取答案文件。

## 2. JSONL 读取规则

JSONL 文件每一行都是一个独立 JSON 对象，编码为 UTF-8。会话对象含 `session_id`、`timestamp` 和 `turns`；每个 turn 含全局唯一的 `turn_id`、`speaker` 和 `text`。

原 LoCoMo 中的图片未公开。本数据包移除图片 URL 与图片描述，并用 `attachment_omitted=true` 标记原本含附件的 turn；入选题目的答案均不依赖这些附件。

## 3. 数据划分与答案提交

- 开发集：可用公开答案调试、做消融实验并在报告中给出结果。
- 评测集：完成 `long_dialogue/test_questions.jsonl` 中的全部问题，并使用 `test_answers.jsonl` 自行测评。
- `dev_predictions_template.jsonl` 和 `test_predictions_template.jsonl` 分别是两部分的预测文件模板；不得删行、增行或修改 `question_id`。
- 每行填写 `answer`、`evidence_turn_ids`、`memory_tokens` 和 `retrieved_memory_tokens`。后两个字段分别记录当前检查点的长期记忆长度和本题实际取出的记忆长度。

## 4. 题目标签

- `single_session`：答案主要来自一个会话。
- `multi_session`：需要合并多个会话的信息。
- `temporal`：需要利用时间表达或会话时间。
- `unanswerable`：问题包含似是而非的主体或前提，正确行为是明确说明无法由对话确定。推荐统一输出 `Cannot be determined from the conversation.`；测评脚本也接受常见的中英文拒答表达。

`evaluation_group` 用于说明最终评测关注点：`retention`（处理后续会话后仍保留前期事实）、`new_information`（吸收后续信息）和 `cross_boundary`（联合前后阶段的信息）。这些分组用于分析增量处理效果，不另设“事实冲突处理”专项考核。

## 5. 来源与许可

长对话部分改编自 LoCoMo（Maharana et al., ACL 2024），仅用于非商业教学。请保留本数据包中的 `ATTRIBUTION.md` 与 `LICENSE_LoCoMo.txt`。
