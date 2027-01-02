#!/usr/bin/env python3
"""Run one baseline and evaluate it so students can verify the full workflow."""

import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parent
DATA = PACKAGE / "02_实验数据" / "long_dialogue"
OUTPUT = PACKAGE / "results" / "quickstart"
PREDICTIONS = OUTPUT / "sliding_window_dev.jsonl"
METRICS = OUTPUT / "sliding_window_dev.metrics.json"


def run(*args: str) -> None:
    print("\n>", " ".join(args), flush=True)
    subprocess.run(args, check=True)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    try:
        import tiktoken  # noqa: F401
    except ImportError:
        raise SystemExit(
            "缺少运行依赖。请先运行：\n"
            f"{sys.executable} -m pip install -r \"{HERE / 'requirements.txt'}\""
        )

    print("快速开始：运行滑动窗口基线，并在开发集上完成一次测评。", flush=True)
    run(
        sys.executable,
        str(HERE / "run_experiment.py"),
        "--data-dir",
        str(DATA),
        "--split",
        "dev",
        "--method",
        "sliding_window",
        "--answerer",
        "extractive",
        "--memory-budget",
        "3000",
        "--retrieval-budget",
        "800",
        "--output",
        str(PREDICTIONS),
    )
    run(
        sys.executable,
        str(HERE / "validate_predictions.py"),
        "--predictions",
        str(PREDICTIONS),
        "--questions",
        str(DATA / "dev_questions.jsonl"),
    )
    run(
        sys.executable,
        str(HERE / "evaluate.py"),
        "--predictions",
        str(PREDICTIONS),
        "--questions",
        str(DATA / "dev_questions.jsonl"),
        "--answers",
        str(DATA / "dev_answers.jsonl"),
        "--output",
        str(METRICS),
    )
    print("\n已跑通：读取对话 → 建立记忆 → 回答问题 → 检查格式 → 计算指标")
    print(f"预测文件：{PREDICTIONS}")
    print(f"测评结果：{METRICS}")
    print("下一步：只修改 03_测评框架/student_method.py；如需使用模型，再修改 student_answerer.py。")
    print("不要修改 04_Baseline示例中的两个基线文件，它们用于对照实验。")


if __name__ == "__main__":
    main()
