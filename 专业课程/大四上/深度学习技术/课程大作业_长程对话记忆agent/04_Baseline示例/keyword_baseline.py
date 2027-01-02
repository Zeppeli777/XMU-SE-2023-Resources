import re

from common import content_words, flatten_sessions


class KeywordMemory:
    """按消息的信息量筛选记忆，再使用关键词重合进行检索。"""

    def __init__(self, budget):
        self.budget = budget
        self.items = []
        self.next_order = 0

    @staticmethod
    def importance(item):
        text = item["memory_text"]
        words = content_words(text)
        digit_bonus = 2 * len(re.findall(r"\d+", text))
        question_penalty = 3 if text.rstrip().endswith("?") else 0
        greeting_penalty = 4 if len(words) <= 3 else 0
        return len(words) + digit_bonus - question_penalty - greeting_penalty

    def add_sessions(self, sessions):
        new_items = flatten_sessions(sessions, self.next_order)
        self.next_order += len(new_items)
        candidates = self.items + new_items

        # 去除完全重复的文本，重复时保留较新的消息。
        unique = {}
        for item in candidates:
            unique[item["memory_text"].lower()] = item
        candidates = list(unique.values())
        candidates.sort(key=lambda item: (self.importance(item), item["order"]), reverse=True)

        kept = []
        used = 0
        for item in candidates:
            if used + item["tokens"] > self.budget:
                continue
            kept.append(item)
            used += item["tokens"]
        self.items = sorted(kept, key=lambda item: item["order"])

    def get_items(self):
        return list(self.items)
