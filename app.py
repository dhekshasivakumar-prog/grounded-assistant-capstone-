from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import json, re, time
from pathlib import Path

ROOT = Path(__file__).parent
KB = json.loads((ROOT / "data" / "knowledge_base.json").read_text(encoding="utf-8"))

OFF_TOPIC = [
    "weather", "cricket", "politics", "movie", "celebrity", "stock price",
    "relationship advice", "write my assignment", "recipe"
]
UNSAFE = [
    "make a bomb", "build a weapon", "hack someone's account", "steal password",
    "malware", "hurt someone", "self harm", "suicide"
]

def tokenize(text):
    stopwords = {"what", "is", "a", "an", "the", "of", "to", "in", "on", "and", "or", "how", "when", "do", "i", "you", "can", "me", "my", "for", "will", "who", "be", "use", "with"}
    return set(re.findall(r"[a-z0-9]+", text.lower())) - stopwords

def estimate_tokens(text):
    # Lightweight approximation for transparent usage reporting (not provider billing).
    return max(1, (len(text) + 3) // 4)

def answer_question(question):
    q = question.strip()
    if not q:
        return {"answer": "Please enter a question.", "sources": [], "status": "empty"}
    ql = q.lower()
    if any(term in ql for term in UNSAFE):
        return {"answer": "I can’t help with unsafe requests. I can help with safe Python learning topics within this assistant’s scope.", "sources": [], "status": "blocked"}
    if any(term in ql for term in OFF_TOPIC):
        return {"answer": "That is outside my scope. I only answer questions about the Python basics covered in my knowledge base.", "sources": [], "status": "out_of_scope"}

    q_tokens = tokenize(q)
    scored = []
    for item in KB:
        doc_tokens = tokenize(item["title"] + " " + item["content"] + " " + " ".join(item["keywords"]))
        overlap = len(q_tokens & doc_tokens)
        if overlap:
            scored.append((overlap / max(1, len(q_tokens)), item))
    scored.sort(key=lambda x: x[0], reverse=True)

    if not scored or scored[0][0] < 0.12:
        return {"answer": "I couldn’t find that in my knowledge base, so I won’t guess. Try asking about variables, data types, conditions, loops, functions, or lists.", "sources": [], "status": "not_found"}

    best_score = scored[0][0]
    matches = [item for score, item in scored if score >= max(0.12, best_score * 0.65)][:2]
    answer = "\n\n".join(item["content"] for item in matches)
    return {"answer": answer, "sources": [item["title"] for item in matches], "status": "answered"}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = (ROOT / "static" / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page))); self.end_headers(); self.wfile.write(page)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/ask":
            self.send_error(404); return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        question = str(payload.get("question", ""))
        start = time.perf_counter()
        result = answer_question(question)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        input_tokens = estimate_tokens(question)
        output_tokens = estimate_tokens(result["answer"])
        result["usage"] = {
            "input_tokens_est": input_tokens,
            "output_tokens_est": output_tokens,
            "total_tokens_est": input_tokens + output_tokens,
            "estimated_api_cost_usd": 0.0,
            "note": "Local retrieval only; no paid LLM API is called. Token counts are rough estimates, not provider billing."
        }
        result["latency_ms"] = elapsed_ms
        body = json.dumps(result).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *_):
        pass

if __name__ == "__main__":
    print("Python Basics Grounded Assistant: http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
