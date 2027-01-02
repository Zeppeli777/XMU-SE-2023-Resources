import json
import re
from pathlib import Path

import tiktoken


ENCODING = tiktoken.get_encoding("cl100k_base")
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "did", "do", "does",
    "for", "from", "had", "has", "have", "he", "her", "hers", "him", "his",
    "how", "i", "in", "is", "it", "its", "me", "my", "of", "on", "or",
    "she", "that", "the", "their", "them", "they", "this", "to", "was",
    "were", "what", "when", "where", "which", "who", "why", "with", "you",
    "your",
}


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def token_count(text):
    return len(ENCODING.encode(text))


def content_words(text):
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if token not in STOPWORDS and len(token) > 1
    }


def turn_to_item(turn, order):
    memory_text = f"{turn['speaker']}: {turn['text']}"
    return {
        "turn_id": turn["turn_id"],
        "memory_text": memory_text,
        "order": order,
        "tokens": token_count(memory_text + "\n"),
    }


def flatten_sessions(sessions, start_order=0):
    items = []
    order = start_order
    for session in sessions:
        for turn in session["turns"]:
            items.append(turn_to_item(turn, order))
            order += 1
    return items


def retrieve_by_words(memory_items, question, budget):
    question_words = content_words(question)
    ranked = []
    max_order = max((item["order"] for item in memory_items), default=1)
    for item in memory_items:
        words = content_words(item["memory_text"])
        overlap = len(question_words & words)
        coverage = overlap / max(len(question_words), 1)
        recency = item["order"] / max(max_order, 1)
        ranked.append((overlap > 0, coverage, overlap, recency, item))
    ranked.sort(key=lambda value: value[:-1], reverse=True)

    selected = []
    used = 0
    for _, _, _, _, item in ranked:
        if used + item["tokens"] > budget:
            continue
        selected.append(item)
        used += item["tokens"]
    return selected, used


def make_prediction(question, memory_items, retrieval_budget, answerer):
    retrieved, used = retrieve_by_words(memory_items, question["question"], retrieval_budget)
    answer = answerer(question, retrieved)
    return {
        "question_id": question["question_id"],
        "case_id": question["case_id"],
        "answer": answer,
        "evidence_turn_ids": [item["turn_id"] for item in retrieved],
        "retrieved_memory_text": [item["memory_text"] for item in retrieved],
        "retrieved_memory_tokens": used,
        "memory_tokens": sum(item["tokens"] for item in memory_items),
    }
