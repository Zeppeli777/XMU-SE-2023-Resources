"""Post-prediction analysis for development examples. No inference is performed."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "03_测评框架"))
from common import read_jsonl, write_jsonl
from evaluate import read_jsonl as read_scoring_records


def development_cases(data, results):
    predictions = read_scoring_records(results / "dev_predictions.jsonl")
    questions = {r["question_id"]: r for r in read_scoring_records(data / "dev_questions.jsonl")}
    references = {r["question_id"]: r for r in read_scoring_records(data / "dev_answers.jsonl")}
    scores = json.loads((results / "dev_metrics.json").read_text(encoding="utf-8"))
    by_id = {r["question_id"]: r for r in scores["per_question"]}
    snapshots = {(r["case_id"], r["checkpoint"]): {i["turn_id"]: i for i in r["items"]}
                 for r in read_jsonl(results / "dev_memory.jsonl")}
    for prediction in predictions:
        qid = prediction["question_id"]
        q, ref = questions[qid], references[qid]
        notes = snapshots[q["case_id"], q["checkpoint"]]
        gold = ref["evidence_turn_ids"]
        retrieved = prediction["evidence_turn_ids"]
        yield {**q, "answer": prediction["answer"], "reference_answer": ref["answer"],
               "scores": by_id[qid], "reference_turn_ids": gold,
               "retained_reference_notes": [notes[k] for k in gold if k in notes],
               "absent_reference_turn_ids": [k for k in gold if k not in notes],
               "retrieved_notes": [notes[k] for k in retrieved],
               "retrieved_memory_tokens": prediction["retrieved_memory_tokens"],
               "memory_tokens": prediction["memory_tokens"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "02_实验数据" / "long_dialogue")
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results")
    parser.add_argument("question_ids", nargs="*")
    args = parser.parse_args()
    cases = {r["question_id"]: r for r in development_cases(args.data_dir, args.results_dir)}
    if args.question_ids:
        rows = [cases[q] for q in args.question_ids]
        write_jsonl(args.results_dir / "memory_retrieval_examples.jsonl", rows)
    else:
        for r in cases.values():
            found = {i["turn_id"] for i in r["retrieved_notes"]} & set(r["reference_turn_ids"])
            print(r["question_id"], f'{r["scores"]["answer_score"]:.3f}',
                  f'gold/saved/retrieved={len(r["reference_turn_ids"])}/'
                  f'{len(r["retained_reference_notes"])}/{len(found)}',
                  r["answer"], "|", r["reference_answer"])


if __name__ == "__main__":
    main()
