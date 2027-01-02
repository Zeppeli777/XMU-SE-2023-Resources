#!/usr/bin/env python3
"""Run one of the simple memory baselines on a question split."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE_DIR = HERE.parent / "04_Baseline示例"
sys.path.insert(0, str(BASELINE_DIR))

from answerers import extractive_answer
from common import make_prediction, read_jsonl, write_jsonl
from keyword_baseline import KeywordMemory
from sliding_window_baseline import SlidingWindowMemory
from student_answerer import generate_answer as student_answer
from student_method import StudentMemory


METHODS = {
    "sliding_window": SlidingWindowMemory,
    "keyword": KeywordMemory,
    "student": StudentMemory,
}

ANSWERERS = {
    "extractive": extractive_answer,
    "student": student_answer,
}


def main():
    parser = argparse.ArgumentParser(description="使用统一流程运行长程记忆实验")
    parser.add_argument("--data-dir", required=True, help="02_实验数据/long_dialogue 路径")
    parser.add_argument("--split", choices=["dev", "test"], required=True)
    parser.add_argument("--method", choices=sorted(METHODS), required=True)
    parser.add_argument("--answerer", choices=sorted(ANSWERERS), default="extractive")
    parser.add_argument("--output", required=True)
    parser.add_argument("--memory-budget", type=int, default=3000)
    parser.add_argument("--retrieval-budget", type=int, default=800)
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    questions = read_jsonl(data_dir / f"{args.split}_questions.jsonl")
    questions_by_case = {}
    for question in questions:
        questions_by_case.setdefault(question["case_id"], []).append(question)

    prediction_by_id = {}
    case_stats = []
    for case_id, case_questions in questions_by_case.items():
        case_dir = data_dir / case_id
        initial_sessions = read_jsonl(case_dir / "initial_sessions.jsonl")
        update_sessions = read_jsonl(case_dir / "update_sessions.jsonl")
        memory = METHODS[args.method](args.memory_budget)

        memory.add_sessions(initial_sessions)
        initial_memory_tokens = sum(item["tokens"] for item in memory.get_items())
        for question in case_questions:
            if question["checkpoint"] == "initial":
                prediction_by_id[question["question_id"]] = make_prediction(
                    question, memory.get_items(), args.retrieval_budget, ANSWERERS[args.answerer]
                )

        memory.add_sessions(update_sessions)
        final_memory_tokens = sum(item["tokens"] for item in memory.get_items())
        for question in case_questions:
            if question["checkpoint"] == "final":
                prediction_by_id[question["question_id"]] = make_prediction(
                    question, memory.get_items(), args.retrieval_budget, ANSWERERS[args.answerer]
                )

        case_stats.append(
            {
                "case_id": case_id,
                "initial_memory_tokens": initial_memory_tokens,
                "final_memory_tokens": final_memory_tokens,
            }
        )

    predictions = [prediction_by_id[row["question_id"]] for row in questions]
    write_jsonl(args.output, predictions)
    stats_path = Path(args.output).with_suffix(".stats.json")
    stats_path.write_text(
        json.dumps(
            {
                "method": args.method,
                "answerer": args.answerer,
                "memory_budget": args.memory_budget,
                "retrieval_budget": args.retrieval_budget,
                "cases": case_stats,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"已生成 {len(predictions)} 条预测：{args.output}")
    print(f"记忆长度统计：{stats_path}")


if __name__ == "__main__":
    main()
