from common import flatten_sessions


class SlidingWindowMemory:
    """只保留时间上最近的完整消息，直到达到记忆上限。"""

    def __init__(self, budget):
        self.budget = budget
        self.items = []
        self.next_order = 0

    def add_sessions(self, sessions):
        new_items = flatten_sessions(sessions, self.next_order)
        self.next_order += len(new_items)
        self.items.extend(new_items)
        while self.items and sum(item["tokens"] for item in self.items) > self.budget:
            self.items.pop(0)

    def get_items(self):
        return list(self.items)
