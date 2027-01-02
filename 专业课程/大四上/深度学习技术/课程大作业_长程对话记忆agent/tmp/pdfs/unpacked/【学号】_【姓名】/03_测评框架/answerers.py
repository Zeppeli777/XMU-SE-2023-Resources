"""Built-in answer generation functions used by every memory method."""


def extractive_answer(question, retrieved_items):
    """Return the most relevant message without calling an external model."""
    if not retrieved_items:
        return "Cannot be determined from the conversation."
    return retrieved_items[0]["memory_text"].split(": ", 1)[-1]
