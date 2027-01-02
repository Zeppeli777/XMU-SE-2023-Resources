"""Incremental sentence memory with per-session quotas and explicit provenance."""
import re
from collections import defaultdict
from datetime import date

from common import content_words, token_count

MONTHS = ("january february march april may june july august september october "
          "november december").split()
SENTENCES = re.compile(r"(?<=[.!?])\s+")
TIME = re.compile(
    r"\b(?:yesterday|today|tomorrow|ago|(?:last|next|this)\s+\w+|"
    + "|".join(MONTHS) + r"|\d{4})\b", re.I)
PERSONAL = re.compile(r"\b(?:i|my|we|our|mine)\b", re.I)
EVENT = re.compile(
    r"\b(?:joined|moved|visited|studied|learned|adopted|started|finished|"
    r"won|named|called|bought|went|met|grew up|working on|planning to)\b", re.I)
CHAT = re.compile(
    r"\b(?:sounds (?:great|awesome|amazing|fun)|good luck|so happy for you|"
    r"thanks for sharing|proud of you|how are you|keep it up|good to hear)\b", re.I)
GREETING = re.compile(r"^(?:(?:hey|hi|hello|thanks|thank you|wow|yeah|yup)\b"
                      r"[\s,!-]*)+", re.I)
NAMES = re.compile(r"\b[A-Z][a-z]{2,}\b")
ORDINARY = set("the this that what when how why yes yeah yup well last next my "
               "it and after before thanks hey since".split())


def session_date(timestamp):
    match = re.search(r"(\d{1,2})\s+([A-Za-z]+),?\s+(\d{4})", timestamp)
    if match and match[2].lower() in MONTHS:
        return date(int(match[3]), MONTHS.index(match[2].lower()) + 1, int(match[1])).isoformat()
    match = re.search(r"\d{4}-\d{2}-\d{2}", timestamp)
    return match[0] if match else ""


def sentence_score(sentence, speakers):
    words = content_words(sentence)
    names = {word.lower() for word in NAMES.findall(sentence)} - speakers - ORDINARY
    # A sentence-initial capital alone is weak evidence for a name.
    names.discard(sentence.split()[0].strip(".,!?:").lower())
    return (min(len(words), 12) * 0.35 + min(len(names), 3) * 2.4
            + 2 * bool(PERSONAL.search(sentence)) + 3 * bool(EVENT.search(sentence))
            + 2.5 * bool(TIME.search(sentence)) + 1.5 * bool(re.search(r'\d|["“]', sentence))
            - 3 * bool(CHAT.search(sentence)) - 4 * sentence.endswith("?"))


def compress(text, speakers):
    scored = []
    for index, sentence in enumerate(SENTENCES.split(text.strip())):
        if not sentence or sentence.endswith("?"):
            continue
        body = GREETING.sub("", sentence).strip()
        if not body or len(content_words(body) - speakers) < 2:
            continue
        score = sentence_score(body, speakers)
        if score >= 3:
            scored.append((score, index, body))
    if not scored:
        return None
    best = sorted(scored, key=lambda row: (-row[0], row[1]))[:2]
    text = " ".join(row[2] for row in sorted(best, key=lambda row: row[1]))
    score = best[0][0] + (0.35 * best[1][0] if len(best) == 2 else 0)
    return text, score


class StudentMemory:
    def __init__(self, budget):
        self.budget = budget
        self.items = []
        self.next_order = 0

    def add_sessions(self, sessions):
        for session in sessions:
            turns = session["turns"]
            day = session_date(session.get("timestamp", ""))
            speakers = {turn["speaker"].lower() for turn in turns}
            candidates = list(self.items)
            for turn in turns:
                order = self.next_order
                self.next_order += 1
                fact = compress(turn["text"], speakers)
                if not fact:
                    continue
                body, score = fact
                speaker = turn["speaker"]
                memory_text = f"{speaker}: {body}" + (f" [{day}]" if day else "")
                candidates.append({
                    "turn_id": turn["turn_id"], "memory_text": memory_text,
                    "order": order, "tokens": token_count(memory_text + "\n"),
                    "_score": score, "_session": session["session_id"],
                    "_speaker": speaker, "_words": frozenset(content_words(body)),
                })
            self.items = self._pack(candidates)

    def _pack(self, candidates):
        ranked = sorted(candidates, key=lambda item: (
            -item["_score"] / (item["tokens"] + 16), item["order"]))
        by_session = defaultdict(list)
        by_source = defaultdict(list)
        for item in ranked:
            if item["tokens"] > self.budget:
                continue
            words = item["_words"]
            previous = by_source[item["_session"], item["_speaker"]]
            if any(len(words & old) >= 0.82 * len(words | old) for old in previous):
                continue
            previous.append(words)
            by_session[item["_session"]].append(item)
        quota = self.budget // max(1, len(by_session))
        kept = []
        spare = set()
        used = 0
        for group in by_session.values():
            local = 0
            for item in group:
                if local + item["tokens"] <= quota:
                    kept.append(item)
                    local += item["tokens"]
                else:
                    spare.add(item["order"])
            used += local
        for item in ranked:
            if item["order"] in spare and used + item["tokens"] <= self.budget:
                kept.append(item)
                used += item["tokens"]
        return sorted(kept, key=lambda item: item["order"])

    def get_items(self):
        return [{key: item[key] for key in ("turn_id", "memory_text", "order", "tokens")}
                for item in self.items]
