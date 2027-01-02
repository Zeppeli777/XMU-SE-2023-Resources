# 基线示例

本目录只提供两种简单的记忆方法及其运行结果，用于理解接口和完成对照实验：

- `sliding_window_baseline.py`：滑动窗口基线，长期记忆只保留末尾一段连续消息。
- `keyword_baseline.py`：根据信息量筛选消息，再按问题与记忆的关键词重合程度进行检索。
- `example_results/`：两个基线在开发集和评测集上的预测、记忆长度统计及测评结果。

两个基线都实现了测评框架要求的记忆接口。请勿修改这两个文件，否则无法保留可比较的对照结果。自拟方法应写在 `03_测评框架/student_method.py` 中。

基线由 `03_测评框架/run_experiment.py` 统一运行。例如，在发布包根目录运行滑动窗口基线：

```bash
python 03_测评框架/run_experiment.py --data-dir 02_实验数据/long_dialogue --split dev --method sliding_window --answerer extractive --memory-budget 3000 --retrieval-budget 800 --output results/sliding_window_dev.jsonl
```

关键词基线只需把 `--method sliding_window` 改为 `--method keyword`。输出检查、指标计算、学生方法接口和回答器接口均位于 `03_测评框架`，具体命令见该目录的 `README.md`。
