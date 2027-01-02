"""Run the course framework, audit its token accounting and export the submission."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parent
FRAME = ROOT / "03_测评框架"
sys.path.insert(0, str(FRAME))
from common import read_jsonl, token_count, write_jsonl
from run_experiment import METHODS
from student_answerer import DIGEST, MODEL, OPTIONS, check_model

FIELDS = ("question_id", "case_id", "answer", "evidence_turn_ids", "memory_tokens",
          "retrieved_memory_tokens")


def course_script(name, *args):
    subprocess.run([sys.executable, str(FRAME / name), *map(str, args)], check=True)


def audit_rows(data, split, method, budget, raw):
    questions = read_jsonl(data / f"{split}_questions.jsonl")
    template = read_jsonl(data.parent / f"{split}_predictions_template.jsonl")
    if not len(raw) == len(template) == len(questions):
        raise ValueError("Prediction, question and template lengths differ")
    snapshots = {}
    history_lengths = []
    for case in dict.fromkeys(q["case_id"] for q in questions):
        memory = METHODS[method](budget)
        for phase, checkpoint in (("initial", "initial"), ("update", "final")):
            sessions = read_jsonl(data / case / f"{phase}_sessions.jsonl")
            for session in sessions:
                memory.add_sessions([session])
                items = memory.get_items()
                counts = [token_count(item["memory_text"] + "\n") for item in items]
                if sum(counts) > budget or counts != [item["tokens"] for item in items]:
                    raise ValueError(f"Invalid memory token count at {session['session_id']}")
                history_lengths.append({"session_id": session["session_id"], "tokens": sum(counts)})
            snapshots[case, checkpoint] = {item["turn_id"]: item for item in memory.get_items()}
    exported = []
    for row, q, blank in zip(raw, questions, template):
        if set(blank) != set(FIELDS) or any(
            blank[key] != row[key] or q[key] != row[key] for key in ("case_id", "question_id")
        ):
            raise ValueError("Template or question order mismatch")
        snapshot = snapshots[q["case_id"], q["checkpoint"]]
        seen = row["evidence_turn_ids"]
        texts = [snapshot[key]["memory_text"] for key in seen]
        actual = sum(token_count(text + "\n") for text in texts)
        if (texts != row["retrieved_memory_text"] or actual != row["retrieved_memory_tokens"]
                or actual > 800 or sum(item["tokens"] for item in snapshot.values()) != row["memory_tokens"]):
            raise ValueError(f"Evidence or token accounting mismatch for {q['question_id']}")
        exported.append({key: row[key] for key in blank})
    return exported, snapshots, history_lengths


def run(data, out, split, method, budget, stem, metrics_name):
    version = check_model()
    questions = data / f"{split}_questions.jsonl"
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        raw_path = stage / "raw.jsonl"
        start = perf_counter()
        course_script("run_experiment.py", "--data-dir", data, "--split", split, "--method",
                      method, "--answerer", "student", "--memory-budget", budget,
                      "--retrieval-budget", 800, "--output", raw_path)
        seconds = perf_counter() - start
        rows, snapshots, lengths = audit_rows(data, split, method, budget, read_jsonl(raw_path))
        prediction = stage / (stem + ".jsonl")
        write_jsonl(prediction, rows)
        stats = json.loads(raw_path.with_suffix(".stats.json").read_text(encoding="utf-8"))
        stats.update(model=MODEL, model_digest=DIGEST, ollama_version=version,
                     options=OPTIONS, prediction_seconds=round(seconds, 2), session_tokens=lengths)
        prediction.with_suffix(".stats.json").write_text(
            json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        course_script("validate_predictions.py", "--predictions", prediction, "--questions", questions,
                      "--memory-budget", budget, "--retrieval-budget", 800)
        course_script("evaluate.py", "--predictions", prediction, "--questions", questions,
                      "--answers", data / f"{split}_answers.jsonl", "--output", stage / metrics_name)
        if stem == "student_3000_dev":
            write_jsonl(stage / "dev_predictions.jsonl", rows)
            (stage / "dev_metrics.json").write_bytes((stage / metrics_name).read_bytes())
            write_jsonl(stage / "dev_memory.jsonl", [
                {"case_id": case, "checkpoint": checkpoint, "items": list(items.values())}
                for (case, checkpoint), items in snapshots.items()])
        for path in stage.iterdir():
            if path.name not in {"raw.jsonl", "raw.stats.json"}:
                os.replace(path, out / path.name)
    print(f"{stem}: {len(rows)} questions in {seconds:.2f}s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--data-dir", type=Path, default=ROOT / "02_实验数据" / "long_dialogue")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.split == "dev":
        for method, budget, stem in (("sliding_window", 3000, "sliding_window_dev"),
                                     ("student", 3000, "student_3000_dev"),
                                     ("student", 1500, "student_1500_dev")):
            run(args.data_dir, args.output_dir, "dev", method, budget, stem, stem + ".metrics.json")
    else:
        run(args.data_dir, args.output_dir, "test", "student", 3000, "test_predictions", "test_metrics.json")


if __name__ == "__main__":
    main()
