# 测评与实验框架

本目录负责统一运行实验、生成预测、检查格式和计算指标。`04_Baseline示例` 只存放两种基线方法及其示例结果，不承担测评流程。

## 目录中的文件

- `run_experiment.py`：统一读取数据、更新记忆、回答问题并生成预测文件。
- `student_method.py`：自拟记忆方法的修改入口。
- `student_answerer.py`：可选的回答模型接口；不使用模型时无需修改。
- `common.py` 和 `answerers.py`：运行框架使用的公共函数和离线回答器。
- `validate_predictions.py`：检查预测字段、题目顺序、证据 ID 和 Token 限制。
- `evaluate.py`：按题型计算答案得分，并计算证据准确率、召回率和 F1。
- `quickstart.py`：从数据读取到指标计算的一键示例。

## 先跑通一次

在发布包根目录运行：

```bash
python 03_测评框架/quickstart.py
```

如果提示缺少依赖：

```bash
python -m pip install -r 03_测评框架/requirements.txt
```

运行结果保存在 `results/quickstart/`。该过程使用 `04_Baseline示例/sliding_window_baseline.py`，不会修改任何数据。

## 完成规定实验

以下命令均在发布包根目录运行。滑动窗口基线：

```bash
python 03_测评框架/run_experiment.py --data-dir 02_实验数据/long_dialogue --split dev --method sliding_window --answerer extractive --memory-budget 3000 --retrieval-budget 800 --output results/sliding_window_dev.jsonl
```

自拟方法的两种容量设置：

```bash
python 03_测评框架/run_experiment.py --data-dir 02_实验数据/long_dialogue --split dev --method student --answerer extractive --memory-budget 3000 --retrieval-budget 800 --output results/student_3000_dev.jsonl
python 03_测评框架/run_experiment.py --data-dir 02_实验数据/long_dialogue --split dev --method student --answerer extractive --memory-budget 1500 --retrieval-budget 800 --output results/student_1500_dev.jsonl
```

请只在 `student_method.py` 中实现自己的记忆方法。若使用本地模型或 API，再修改 `student_answerer.py`，并将所有对照实验的 `--answerer extractive` 统一改成 `--answerer student`。预测程序不得读取 `dev_answers.jsonl` 或 `test_answers.jsonl`。

确定最终方法后，把 `--split dev` 改为 `--split test`，以 3000 Token 的长期记忆上限生成评测集结果。

## 检查并测评结果

开发集示例：

```bash
python 03_测评框架/validate_predictions.py --predictions results/dev_predictions.jsonl --questions 02_实验数据/long_dialogue/dev_questions.jsonl --memory-budget 3000 --retrieval-budget 800
python 03_测评框架/evaluate.py --predictions results/dev_predictions.jsonl --questions 02_实验数据/long_dialogue/dev_questions.jsonl --answers 02_实验数据/long_dialogue/dev_answers.jsonl --output results/dev_metrics.json
```

评测集示例：

```bash
python 03_测评框架/validate_predictions.py --predictions results/test_predictions.jsonl --questions 02_实验数据/long_dialogue/test_questions.jsonl --memory-budget 3000 --retrieval-budget 800
python 03_测评框架/evaluate.py --predictions results/test_predictions.jsonl --questions 02_实验数据/long_dialogue/test_questions.jsonl --answers 02_实验数据/long_dialogue/test_answers.jsonl --output results/test_metrics.json
```

检查 1500 Token 实验时，将 `--memory-budget 3000` 改为 `--memory-budget 1500`。

预测文件每行必须包含：

```json
{"question_id": "CASE_D01-Q01", "case_id": "CASE_D01", "answer": "guinea pig", "evidence_turn_ids": ["CASE_D01-S13-T003"], "memory_tokens": 2977, "retrieved_memory_tokens": 120}
```

## 指标说明

- 单会话事实和时间推理题：计算规范化后的答案词语 F1。
- 多会话信息整合题：拆分答案要点并进行一对一匹配，漏答和多报都会扣分。
- 无法确定题：检查系统是否明确拒绝作答，不计算词语重合度。推荐输出 `Cannot be determined from the conversation.`，常见的中英文拒答表达也可以识别。
- 证据指标：比较预测的 `evidence_turn_ids` 和参考证据，计算准确率、召回率和 F1；无法确定题不计算证据指标。

`normalized_exact_match` 仅作为诊断信息。BERTScore、LLM Judge 等语义指标可以用于补充分析，但不是必做指标。答案文件只能在预测生成完毕后交给 `evaluate.py` 使用。
