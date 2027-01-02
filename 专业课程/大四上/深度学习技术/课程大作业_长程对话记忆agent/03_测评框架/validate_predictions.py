#!/usr/bin/env python3
"""Check prediction file structure and question order before submission."""

import argparse
import json
from pathlib import Path


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_turn_phases(data_dir, case_ids):
    phases = {}
    for case_id in case_ids:
        case_dir = data_dir / case_id
        for filename, phase in (
            ("initial_sessions.jsonl", "initial"),
            ("update_sessions.jsonl", "update"),
        ):
            path = case_dir / filename
            if not path.exists():
                raise FileNotFoundError(f"找不到会话文件：{path}")
            for session in read_jsonl(path):
                for turn in session.get("turns", []):
                    phases[turn["turn_id"]] = phase
    return phases


def is_nonnegative_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def main():
    parser = argparse.ArgumentParser(description="检查预测文件格式")
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--questions", required=True)
    parser.add_argument("--memory-budget", type=int, default=3000)
    parser.add_argument("--retrieval-budget", type=int, default=800)
    args = parser.parse_args()

    if args.memory_budget <= 0 or args.retrieval_budget <= 0:
        raise SystemExit("memory-budget 和 retrieval-budget 必须是正整数")

    questions = read_jsonl(args.questions)
    predictions = read_jsonl(args.predictions)
    turn_phases = load_turn_phases(
        Path(args.questions).resolve().parent,
        {row["case_id"] for row in questions},
    )
    expected = [row["question_id"] for row in questions]
    actual = [row.get("question_id") for row in predictions]
    errors = []
    if actual != expected:
        errors.append("question_id 的数量、顺序或内容与问题文件不一致")
    if len(actual) != len(set(actual)):
        errors.append("预测文件中存在重复 question_id")
    for index, row in enumerate(predictions, 1):
        question = questions[index - 1] if index <= len(questions) else None
        if question and row.get("case_id") != question["case_id"]:
            errors.append(f"第 {index} 行 case_id 与题目不一致")
        if not isinstance(row.get("answer"), str) or not row.get("answer", "").strip():
            errors.append(f"第 {index} 行 answer 为空或不是字符串")
        evidence = row.get("evidence_turn_ids")
        if not isinstance(evidence, list):
            errors.append(f"第 {index} 行 evidence_turn_ids 不是列表")
        else:
            if any(not isinstance(item, str) for item in evidence):
                errors.append(f"第 {index} 行 evidence_turn_ids 中存在非字符串")
            if len(evidence) != len(set(evidence)):
                errors.append(f"第 {index} 行 evidence_turn_ids 中存在重复项")
            if question:
                for turn_id in evidence:
                    if not isinstance(turn_id, str):
                        continue
                    if turn_id not in turn_phases:
                        errors.append(f"第 {index} 行包含不存在的证据ID：{turn_id}")
                    elif not turn_id.startswith(question["case_id"] + "-"):
                        errors.append(f"第 {index} 行证据不属于案例 {question['case_id']}：{turn_id}")
                    elif question["checkpoint"] == "initial" and turn_phases[turn_id] != "initial":
                        errors.append(f"第 {index} 行 initial 问题引用了后续会话：{turn_id}")

        memory_tokens = row.get("memory_tokens")
        retrieved_tokens = row.get("retrieved_memory_tokens")
        if not is_nonnegative_int(memory_tokens):
            errors.append(f"第 {index} 行 memory_tokens 缺失或不是非负整数")
        elif memory_tokens > args.memory_budget:
            errors.append(
                f"第 {index} 行 memory_tokens={memory_tokens}，超过上限 {args.memory_budget}"
            )
        if not is_nonnegative_int(retrieved_tokens):
            errors.append(f"第 {index} 行 retrieved_memory_tokens 缺失或不是非负整数")
        elif retrieved_tokens > args.retrieval_budget:
            errors.append(
                f"第 {index} 行 retrieved_memory_tokens={retrieved_tokens}，超过上限 {args.retrieval_budget}"
            )
        elif is_nonnegative_int(memory_tokens) and retrieved_tokens > memory_tokens:
            errors.append(
                f"第 {index} 行 retrieved_memory_tokens={retrieved_tokens}，大于当前长期记忆长度 {memory_tokens}"
            )
    if errors:
        print("检查失败：")
        for item in errors:
            print(f"- {item}")
        raise SystemExit(1)
    print(f"检查通过：共 {len(predictions)} 条预测，question_id 与问题文件完全一致。")


if __name__ == "__main__":
    main()
