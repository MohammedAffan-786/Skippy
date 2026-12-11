import json
import math
import os
import re
from collections import Counter
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "skyppy_faqs.json"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "my", "of", "on",
    "or", "the", "there", "this", "to", "what", "when", "where", "which",
    "who", "will", "with", "you", "your", "me", "we", "our", "any", "am",
}

REFUSAL_MESSAGE = (
    "I'm sorry, I don't have information about that in Skyppy's courier help "
    "document. I don't want to guess or give you inaccurate details—would you "
    "like me to connect you with a human support agent?"
)


def tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[^a-z0-9₹]+", " ", text)
    tokens = [t for t in text.split() if t and t not in STOPWORDS]
    # Add bigrams for sharper phrase matching (e.g., "weight limit", "human agent")
    bigrams = [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    return tokens + bigrams


class SkyppyRAG:
    def __init__(self, faq_path: Path = DATA_PATH, min_score: float = 0.14):
        self.faq_path = faq_path
        self.min_score = min_score
        with open(self.faq_path, "r", encoding="utf-8") as f:
            self.faqs: list[dict[str, Any]] = json.load(f)

        self.doc_tokens: list[list[str]] = []
        for faq in self.faqs:
            # Weight question + category slightly higher by repeating question once
            combined = f"{faq['category']} {faq['question']} {faq['question']} {faq['answer']}"
            self.doc_tokens.append(tokenize(combined))

        self.idf = self._compute_idf(self.doc_tokens)
        self.doc_vectors = [self._tfidf_vector(toks) for toks in self.doc_tokens]

    def _compute_idf(self, docs: list[list[str]]) -> dict[str, float]:
        n_docs = len(docs)
        df: Counter[str] = Counter()
        for toks in docs:
            for term in set(toks):
                df[term] += 1
        return {
            term: math.log((n_docs + 1) / (freq + 1)) + 1.0
            for term, freq in df.items()
        }

    def _tfidf_vector(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        total = max(len(tokens), 1)
        vec: dict[str, float] = {}
        for term, cnt in counts.items():
            if term in self.idf:
                vec[term] = (cnt / total) * self.idf[term]
        return vec

    @staticmethod
    def _cosine_similarity(v1: dict[str, float], v2: dict[str, float]) -> float:
        if not v1 or not v2:
            return 0.0
        dot = sum(val * v2.get(term, 0.0) for term, val in v1.items())
        norm1 = math.sqrt(sum(val * val for val in v1.values()))
        norm2 = math.sqrt(sum(val * val for val in v2.values()))
        if norm1 == 0.0 or norm2 == 0.0:
            return 0.0
        return dot / (norm1 * norm2)

    def retrieve(self, query: str, top_k: int = 3) -> list[tuple[dict[str, Any], float]]:
        q_tokens = tokenize(query)
        q_vec = self._tfidf_vector(q_tokens)
        scored = [
            (faq, self._cosine_similarity(q_vec, d_vec))
            for faq, d_vec in zip(self.faqs, self.doc_vectors)
        ]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def _generate_with_gemini(
        self, question: str, candidates: list[tuple[dict[str, Any], float]]
    ) -> Optional[dict[str, Any]]:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return None

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            context_blocks = "\n\n".join(
                f"[{faq['id']} | {faq['category']}]\nQ: {faq['question']}\nA: {faq['answer']}"
                for faq, _ in candidates
            )
            system_prompt = (
                "You are Skyppy's Customer Support Assistant. "
                "Answer the customer's question ONLY using the provided FAQ excerpts. "
                "Do NOT use outside knowledge, do NOT extrapolate, and do NOT guess. "
                "If the provided FAQs do not directly answer the question, respond with exact JSON: "
                '{"answered": false, "source_id": null, "answer": "NOT_IN_DOCUMENT"}. '
                "Otherwise respond with JSON: "
                '{"answered": true, "source_id": "<FAQ-XX>", "answer": "<concise grounded answer>"}.'
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"FAQ EXCERPTS:\n{context_blocks}\n\nCUSTOMER QUESTION:\n{question}",
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.0,
                    response_mime_type="application/json",
                ),
            )
            parsed = json.loads(response.text)
            return parsed
        except Exception:
            return None

    def answer_question(self, question: str) -> dict[str, Any]:
        cleaned = question.strip()
        if not cleaned:
            return {
                "answered": False,
                "answer": REFUSAL_MESSAGE,
                "source_faq": None,
                "handoff_offered": True,
                "mode": "grounded-fallback",
                "top_score": 0.0,
            }

        candidates = self.retrieve(cleaned, top_k=3)
        top_faq, top_score = candidates[0]

        if top_score < self.min_score:
            return {
                "answered": False,
                "answer": REFUSAL_MESSAGE,
                "source_faq": None,
                "handoff_offered": True,
                "mode": "retrieval-threshold-refusal",
                "top_score": round(top_score, 4),
            }

        # Try Gemini grounded synthesis if GEMINI_API_KEY is configured
        gemini_result = self._generate_with_gemini(cleaned, candidates)
        if gemini_result is not None:
            if not gemini_result.get("answered") or gemini_result.get("answer") == "NOT_IN_DOCUMENT":
                return {
                    "answered": False,
                    "answer": REFUSAL_MESSAGE,
                    "source_faq": None,
                    "handoff_offered": True,
                    "mode": "gemini-grounded-refusal",
                    "top_score": round(top_score, 4),
                }
            source_id = gemini_result.get("source_id") or top_faq["id"]
            matched_faq = next((f for f, _ in candidates if f["id"] == source_id), top_faq)
            return {
                "answered": True,
                "answer": gemini_result["answer"],
                "source_faq": {
                    "id": matched_faq["id"],
                    "category": matched_faq["category"],
                    "question": matched_faq["question"],
                    "score": round(top_score, 4),
                },
                "handoff_offered": False,
                "mode": "gemini-rag",
                "top_score": round(top_score, 4),
            }

        # Deterministic extractive fallback when no GEMINI_API_KEY is set
        return {
            "answered": True,
            "answer": top_faq["answer"],
            "source_faq": {
                "id": top_faq["id"],
                "category": top_faq["category"],
                "question": top_faq["question"],
                "score": round(top_score, 4),
            },
            "handoff_offered": False,
            "mode": "tfidf-extractive-rag",
            "top_score": round(top_score, 4),
        }
