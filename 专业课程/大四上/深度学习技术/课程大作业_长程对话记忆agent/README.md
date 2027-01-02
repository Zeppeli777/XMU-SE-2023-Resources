# 长程对话记忆实验

【姓名】　【学号】

本方案采用按会话分配空间的增量事实记忆模块。在 3000 Token 限制下，开发集答案得分从滑动窗口基线的 0.1662 提升至 0.3409，评测集答案得分为 0.3172，证据 F1 为 0.0451。四组实验结果与案例分析见 `report.pdf`。

## 准备课程数据

在解压后的 `【学号】_【姓名】` 目录下运行命令。将课程包中的 `02_实验数据` 合并到同名目录，保留以下结构。每个案例目录中都应有 `initial_sessions.jsonl` 和 `update_sessions.jsonl`。

```text
02_实验数据/
  dev_predictions_template.jsonl
  test_predictions_template.jsonl
  long_dialogue/
    dev_questions.jsonl    dev_answers.jsonl
    test_questions.jsonl   test_answers.jsonl
    CASE_D01/  CASE_D02/  CASE_T01/  CASE_T02/
```

如果已有课程数据，把下文的 `$data` 设为现有的 `long_dialogue` 路径即可。两份预测模板应放在它的上一级目录。

## 核对已有结果

复核分数只需 Python，无需安装模型。以下 PowerShell 命令检查题目顺序、证据 ID 和长度限制，并把得分打印到终端，保留原有结果文件。

```powershell
$data = ".\02_实验数据\long_dialogue"
foreach ($split in "dev", "test") {
    $pred = ".\results\${split}_predictions.jsonl"
    $questions = "$data\${split}_questions.jsonl"
    python .\03_测评框架\validate_predictions.py --predictions $pred --questions $questions
    python .\03_测评框架\evaluate.py --predictions $pred --questions $questions --answers "$data\${split}_answers.jsonl"
}
```

## 重新运行实验

实验使用 Windows、Python 3.11.14、tiktoken 0.12.0、Ollama 0.40.5 和 NVIDIA GeForce RTX 4060 Laptop GPU（8 GB）。启动 Ollama 桌面应用，或在另一个终端运行 `ollama serve`。首次安装依赖、下载模型和缓存 `cl100k_base` 词表时需要联网。

```powershell
python -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
ollama pull qwen2.5:7b-instruct-q4_K_M
```

先运行三组开发集实验，再根据预测和记忆快照导出报告的四个案例。导出案例时不调用模型。

```powershell
$data = ".\02_实验数据\long_dialogue"
& $python reproduce.py dev --data-dir $data --output-dir reproduced
& $python evaluate_cases.py --data-dir $data --results-dir reproduced CASE_D01-Q05 CASE_D02-Q09 CASE_D01-Q12 CASE_D02-Q16
```

评测集只用定稿的 3000 Token 配置运行一次。下面的命令会重新生成预测。若只需复核原成绩，使用前面的评分命令即可。

```powershell
& $python reproduce.py test --data-dir $data --output-dir reproduced
```

示例把新结果写入 `reproduced`。省略 `--output-dir` 时，程序会写入 `results` 并覆盖同名文件。

| 数据集 | 记忆方法 | 上限（Token） | 40 题预测用时 |
|---|---|---:|---:|
| 开发集 | 滑动窗口 | 3000 | 50.10 秒 |
| 开发集 | 按会话分配 | 3000 | 26.37 秒 |
| 开发集 | 按会话分配 | 1500 | 26.78 秒 |
| 评测集 | 按会话分配 | 3000 | 27.60 秒 |

四组预测合计约 2 分 11 秒，包含框架启动和模型请求。安装、下载、校验和评分时间另计。滑动窗口组最先调用模型，耗时可能包含模型加载时间。

## 实现和计分

- `03_测评框架/student_method.py` 按会话更新记忆。每条记忆的 Token 数包含发言日期和末尾换行。原始 `turn_id` 用来追溯发言。
- `03_测评框架/common.py` 按问题和记忆中的重合词检索，每题最多取 800 个 Token。框架把取回的全部 ID 都算作预测证据。无法确定题只计答案得分。
- `03_测评框架/student_answerer.py` 保存英文提示词。四组均通过本机 `127.0.0.1:11434` 调用 `qwen2.5:7b-instruct-q4_K_M`，只将问题正文和检索片段交给模型。参数固定为 `temperature=0`、`seed=42`、`num_ctx=4096` 和 `num_predict=96`。
- `reproduce.py` 在预测前核对模型标签和 SHA-256 摘要。预测后逐次重放会话，检查证据 ID、检索文本和 Token 数，按模板导出六个字段，再调用课程脚本校验和评分。参考答案只用于预测后的评分和案例分析。

本次实验的模型摘要为 `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`。如果同名模型的摘要改变，程序会停止。不同硬件或推理引擎版本也可能影响生成结果。

## 结果文件

| `results/` 中的文件 | 内容 |
|---|---|
| `dev_predictions.jsonl`、`test_predictions.jsonl` | 两份正式预测，各 40 行，按课程模板排列 |
| `dev_metrics.json`、`test_metrics.json` | 总分、分题型得分和逐题评分 |
| `sliding_window_dev`、`student_3000_dev`、`student_1500_dev` 开头的文件 | 三组开发集预测、评分和统计。正式开发集结果与 `student_3000_dev` 一致 |
| `*.stats.json` | 每组的模型参数、预测用时、逐次会话和两个检查点的记忆长度 |
| `dev_memory.jsonl` | 开发集按会话分配 3000 Token 时，两段对话在更新前后的四份记忆快照 |
| `memory_retrieval_examples.jsonl` | 四个案例的问答、得分、参考证据、检索顺序和实际取回的文本 |

报告 5.1 节统计人名重合时，对每道可答题及其检索文本调用 `common.content_words`。两个词集的交集非空且只含 Caroline、Melanie、Gina、Jon 中的名字时，计为一条。5.3 节按每题的 `turn_id` 核对标注、记忆快照和检索列表。

数据由课程组根据 LoCoMo 改编，出处及使用条件见 `02_实验数据/ATTRIBUTION.md` 和 `02_实验数据/LICENSE_LoCoMo.txt`。
