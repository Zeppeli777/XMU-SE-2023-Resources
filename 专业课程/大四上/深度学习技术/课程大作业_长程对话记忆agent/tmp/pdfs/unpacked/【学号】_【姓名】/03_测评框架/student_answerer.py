"""Fixed local Qwen answerer for every memory method."""
import json
from functools import lru_cache
from urllib.request import ProxyHandler, Request, build_opener

MODEL = "qwen2.5:7b-instruct-q4_K_M"
DIGEST = "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e"
ENDPOINT = "http://127.0.0.1:11434/api/"
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 96}
REFUSAL = "Cannot be determined from the conversation."
SYSTEM_PROMPT = (
    "Answer the English question using only the retrieved conversation notes. "
    "Match the person and the event; a question in the notes is not evidence that its premise is true. "
    "Use a note's bracketed date as the date it was spoken, and resolve relative times when possible. "
    "Reply only with the shortest accurate answer in English. Use names or noun phrases when appropriate. "
    "For questions asking for several facts, give all supported distinct items separated by commas. "
    "If the notes do not establish the requested fact, reply exactly: " + REFUSAL
)
_LOCAL = build_opener(ProxyHandler({}))


def request_json(route, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = Request(ENDPOINT + route, data=data, headers={"Content-Type": "application/json"})
    with _LOCAL.open(req, timeout=240) as response:
        return json.load(response)


@lru_cache(maxsize=1)
def check_model():
    models = request_json("tags")["models"]
    if not any(m["name"] == MODEL and m["digest"] == DIGEST for m in models):
        raise RuntimeError(f"Local Ollama requires {MODEL} with digest {DIGEST}")
    return request_json("version")["version"]


def generate_answer(question, retrieved_items):
    check_model()
    if not retrieved_items:
        return REFUSAL
    notes = "\n".join(item["memory_text"] for item in retrieved_items)
    response = request_json("chat", {
        "model": MODEL, "stream": False, "options": OPTIONS,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Notes:\n{notes}\n\nQuestion: {question['question']}"},
        ],
    })
    answer = response["message"]["content"].strip()
    if not answer or not response.get("done") or response.get("done_reason") == "length":
        raise RuntimeError("Local model returned an empty or incomplete answer")
    return answer
