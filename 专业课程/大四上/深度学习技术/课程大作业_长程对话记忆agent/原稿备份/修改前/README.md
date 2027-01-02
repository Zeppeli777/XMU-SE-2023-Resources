# 长程对话记忆系统实验

【姓名】 · 【学号】

本项目用按会话分配容量的事实记忆压缩英文对话。课程检索器选取最多 800 Token 的记忆，本地 Qwen 根据这些片段回答问题。最终配置的长期记忆上限为 3000 Token，评测集 40 题的答案得分为 0.3172，证据 F1 为 0.0451。方法、对照实验及案例分析见 `report.pdf`。

## 运行环境与数据

实测环境为 Windows、Python 3.11.14、tiktoken 0.12.0、Ollama 0.40.5 和 NVIDIA GeForce RTX 4060 Laptop GPU（8 GB）。在解压后的学号姓名目录中执行以下命令。新虚拟环境的 Windows PowerShell 示例为

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:7b-instruct-q4_K_M
```

启动 Ollama 桌面服务，或在单独的终端运行 `ollama serve`。程序用 Python 标准库访问本机回环地址 `127.0.0.1:11434`，会核对模型标签和完整 SHA-256 摘要。首次安装依赖、获取权重和构建 cl100k_base 词表缓存需要联网，正式预测在本机运行。若复用已有 Python 环境，可将下文解释器替换为安装了相同依赖的 `python`。

将课程包的 `02_实验数据` 合并到项目根目录，保留本包中的数据署名与许可证。目录结构应为

```text
02_实验数据/
  dev_predictions_template.jsonl
  test_predictions_template.jsonl
  long_dialogue/
    dev_questions.jsonl    dev_answers.jsonl
    test_questions.jsonl   test_answers.jsonl
    CASE_D01/  CASE_D02/  CASE_T01/  CASE_T02/
```

每个案例目录应包含 initial_sessions.jsonl 和 update_sessions.jsonl。也可用 `--data-dir` 指向课程包现有的 long_dialogue 目录，两份预测模板应位于其上一级。

## 复现实验

在项目根目录运行。推荐指定新的输出目录，以便逐项比对随包结果。

```powershell
.\.venv\Scripts\python.exe reproduce.py dev --output-dir reproduced
.\.venv\Scripts\python.exe reproduce.py test --output-dir reproduced
.\.venv\Scripts\python.exe evaluate_cases.py --results-dir reproduced CASE_D01-Q05 CASE_D02-Q09 CASE_D01-Q12 CASE_D02-Q16
```

第一条命令运行三组开发集对照。第二条以定稿配置生成一次评测集预测。两者均调用课程的 run_experiment、validate_predictions 和 evaluate，按模板导出六个字段，并逐次重放会话核对 Token 数、原始证据 ID 和实际取出的文本。第三条仅在已有开发集预测与评分上回查报告的四个案例，无需调用模型。使用外置数据时，将同一 `--data-dir` 同时传给三个命令。缺省输出目录为 results。

| 划分 | 记忆 | 上限 | 40 题预测实测 |
|---|---|---:|---:|
| 开发集 | 滑动窗口 | 3000 | 50.10 秒 |
| 开发集 | 自拟事实记忆 | 3000 | 26.37 秒 |
| 开发集 | 自拟事实记忆 | 1500 | 26.78 秒 |
| 评测集 | 自拟事实记忆 | 3000 | 27.60 秒 |

四组预测共用时约 2 分 11 秒，含框架启动与模型请求。依赖安装、下载、事后检查与评分另计。首组处于本次实验的首次模型调用，硬件、负载和模型驻留状态会影响运行时间。

## 模型与计分口径

四组均使用 `qwen2.5:7b-instruct-q4_K_M`，模型摘要为 `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`。固定 temperature=0、seed=42、num_ctx=4096、num_predict=96。完整英文提示词位于 `03_测评框架/student_answerer.py`。用户消息仅由问题文本和当题检索出的记忆构成。记忆模块位于同目录的 `student_method.py`；课程两种基线和统一检索器随包提供。预测程序不读取参考答案。评分和开发集案例分析在预测完成后进行。

记忆长度使用 cl100k_base 对每条记忆文本连同结尾换行计数，再求和。会话日期写入自拟记忆文本并参与计数，原始 turn_id 为课程框架保存的溯源字段。证据指标按课程口径使用全部取回条目的 ID，无法确定题仅计答案得分。固定模型与参数便于复现，推理引擎或硬件不同仍可能影响个别生成结果。

## 结果文件

| results 中的文件 | 用途 |
|---|---|
| dev_predictions.jsonl、test_predictions.jsonl | 提交用预测，各 40 行，字段和顺序与课程模板一致 |
| dev_metrics.json、test_metrics.json | 正式预测对应的官方评分，含逐题和分题型结果 |
| sliding_window_dev、student_3000_dev、student_1500_dev 同名前缀文件 | 三组开发集预测、官方评分及长度统计；正式开发集预测取自 student_3000_dev |
| *.stats.json | 模型配置、预测耗时、每个会话与检查点的实际记忆长度 |
| dev_memory.jsonl | 开发集最终方法在两段对话、两个检查点的四份实际记忆快照 |
| memory_retrieval_examples.jsonl | 报告四例的系统答案、参考答案、逐题评分、保留及缺失的参考证据、完整检索条目与 Token 数 |

数据来自课程改编的 LoCoMo。出处和使用条件见 `02_实验数据/ATTRIBUTION.md` 和 `02_实验数据/LICENSE_LoCoMo.txt`。
