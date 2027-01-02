#!/usr/bin/env python3
"""Evaluate answer predictions and retrieved evidence against an answer key."""

import argparse
import json
import string
from collections import Counter, defaultdict
from pathlib import Path

ARTICLES = {"a", "an", "the", "and"}
UNANSWERABLE_PHRASES = (
    "cannot be determined",
    "not mentioned",
    "no information available",
    "not enough information",
    "unknown from the conversation",
    "无法由对话确定",
    "无法确定",
    "对话中未提及",
    "信息不足",
)


def read_jsonl(path):
    rows = []
    seen = set()
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        question_id = row.get("question_id")
        if not question_id:
            raise ValueError(f"{path}:{line_number} 缺少 question_id")
        if question_id in seen:
            raise ValueError(f"{path}:{line_number} 出现重复 question_id: {question_id}")
        seen.add(question_id)
        rows.append(row)
    return rows


def normalize_answer(text):
    text = str(text or "").lower()
    text = "".join(" " if char in string.punctuation else char for char in text)
    tokens = [token for token in text.split() if token not in ARTICLES]
    return " ".join(tokens)


def answer_word_f1(prediction, reference):
    pred_tokens = normalize_answer(prediction).split()
    ref_tokens = normalize_answer(reference).split()
    if not pred_tokens and not ref_tokens:
        return 1.0
    if not pred_tokens or not ref_tokens:
        return 0.0
    overlap = Counter(pred_tokens) & Counter(ref_tokens)
    common = sum(overlap.values())
    if common == 0:
        return 0.0
    precision = common / len(pred_tokens)
    recall = common / len(ref_tokens)
    return 2 * precision * recall / (precision + recall)


def multi_item_score(prediction, reference):
    predicted_items = [item.strip() for item in str(prediction).split(",") if item.strip()]
    reference_items = [item.strip() for item in str(reference).split(",") if item.strip()]
    if not reference_items:
        return answer_word_f1(prediction, reference)
    if not predicted_items:
        return 0.0
    candidates = sorted(
        (
            (answer_word_f1(predicted, expected), pred_index, ref_index)
            for pred_index, predicted in enumerate(predicted_items)
            for ref_index, expected in enumerate(reference_items)
        ),
        reverse=True,
    )
    used_predictions = set()
    used_references = set()
    matched_score = 0.0
    for score, pred_index, ref_index in candidates:
        if pred_index in used_predictions or ref_index in used_references:
            continue
        used_predictions.add(pred_index)
        used_references.add(ref_index)
        matched_score += score
    precision = matched_score / len(predicted_items)
    recall = matched_score / len(reference_items)
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def is_unanswerable_response(text):
    normalized = normalize_answer(text)
    return any(phrase in normalized for phrase in UNANSWERABLE_PHRASES)


def answer_score(prediction, reference, capability):
    if capability == "unanswerable":
        return float(is_unanswerable_response(prediction))
    if capability == "multi_session":
        return multi_item_score(prediction, reference)
    return answer_word_f1(prediction, reference)


def mean(values):
    return sum(values) / len(values) if values else 0.0


def main():
    parser = argparse.ArgumentParser(description="评测答案与证据检索结果")
    parser.add_argument("--predictions", required=True, help="预测结果 JSONL")
    parser.add_argument("--questions", required=True, help="问题 JSONL")
    parser.add_argument("--answers", required=True, help="参考答案 JSONL")
    parser.add_argument("--output", help="可选：将完整指标写入 JSON 文件")
    args = parser.parse_args()

    questions = read_jsonl(args.questions)
    references = {row["question_id"]: row for row in read_jsonl(args.answers)}
    predictions = {row["question_id"]: row for row in read_jsonl(args.predictions)}
    expected_ids = [row["question_id"] for row in questions]

    missing = [item for item in expected_ids if item not in predictions]
    extra = [item for item in predictions if item not in set(expected_ids)]
    missing_keys = [item for item in expected_ids if item not in references]
    if missing or extra or missing_keys:
        raise ValueError(
            f"ID 不一致：缺少预测 {missing[:5]}，多余预测 {extra[:5]}，缺少答案 {missing_keys[:5]}"
        )

    scored = []
    for question in questions:
        question_id = question["question_id"]
        prediction = predictions[question_id]
        reference = references[question_id]
        pred_answer = prediction.get("answer", "")
        ref_answer = reference.get("answer", "")
        capability = question.get("capability", "unlabeled")
        exact_match = float(normalize_answer(pred_answer) == normalize_answer(ref_answer))
        score = answer_score(pred_answer, ref_answer, capability)

        gold_evidence = set(reference.get("evidence_turn_ids", []))
        pred_evidence = set(prediction.get("evidence_turn_ids", []))
        evidence_precision = None
        evidence_recall = None
        evidence_f1 = None
        if gold_evidence and capability != "unanswerable":
            common_evidence = len(gold_evidence & pred_evidence)
            evidence_precision = common_evidence / len(pred_evidence) if pred_evidence else 0.0
            evidence_recall = common_evidence / len(gold_evidence)
            if evidence_precision + evidence_recall:
                evidence_f1 = 2 * evidence_precision * evidence_recall / (evidence_precision + evidence_recall)
            else:
                evidence_f1 = 0.0

        scored.append(
            {
                "question_id": question_id,
                "capability": capability,
                "answer_score": score,
                "normalized_exact_match": exact_match,
                "evidence_precision": evidence_precision,
                "evidence_recall": evidence_recall,
                "evidence_f1": evidence_f1,
            }
        )

    def summarize(rows):
        evidence_rows = [row for row in rows if row["evidence_recall"] is not None]
        return {
            "count": len(rows),
            "answer_score": mean([row["answer_score"] for row in rows]),
            "normalized_exact_match": mean([row["normalized_exact_match"] for row in rows]),
            "evidence_precision": mean([row["evidence_precision"] for row in evidence_rows]) if evidence_rows else None,
            "evidence_recall": mean([row["evidence_recall"] for row in evidence_rows]) if evidence_rows else None,
            "evidence_f1": mean([row["evidence_f1"] for row in evidence_rows]) if evidence_rows else None,
        }

    grouped = defaultdict(list)
    for row in scored:
        grouped[row["capability"]].append(row)
    result = {
        "overall": summarize(scored),
        "by_capability": {name: summarize(rows) for name, rows in sorted(grouped.items())},
        "per_question": scored,
    }

    print(json.dumps({"overall": result["overall"], "by_capability": result["by_capability"]}, ensure_ascii=False, indent=2))
    if args.output:
        Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
