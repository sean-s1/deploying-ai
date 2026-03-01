"""Minimal semantic query service (keyword-based placeholder).

This module provides a tiny in-memory dataset and a simple scoring function that
counts token overlap between the user query and each passage. It returns the top
matches and a short synthesized answer.

Replace or extend this module with a ChromaDB-backed vector store for production/grading.
"""
from typing import List, Tuple
import re

# Tiny example corpus (kept small so repo stays lightweight)
CORPUS = [
    {"id": "p1", "text": "Managing oneself is about knowing your strengths and how you perform."},
    {"id": "p2", "text": "Peter Drucker advises professionals to focus on their contributions."},
    {"id": "p3", "text": "Career planning can benefit from regular review of priorities and values."},
    {"id": "p4", "text": "AI professionals should learn how to evaluate models and use evidence-based methods."},
]


def _tokens(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


def semantic_search(query: str, top_k: int = 2) -> List[Tuple[str, float, str]]:
    qtokens = set(_tokens(query))
    scores = []
    for doc in CORPUS:
        dtoks = set(_tokens(doc["text"]))
        overlap = len(qtokens & dtoks)
        score = overlap / (1 + len(dtoks))
        scores.append((doc["id"], score, doc["text"]))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:top_k]


def answer_from_corpus(query: str) -> str:
    results = semantic_search(query, top_k=3)
    if not results or results[0][1] == 0:
        return "I couldn't find relevant passages in my small local corpus. Try a different question or expand the dataset."
    summary_lines = [f"- {r[2]}" for r in results]
    return "I found these relevant passages:\n" + "\n".join(summary_lines)
"""Minimal semantic query service (keyword-based placeholder).

This module provides a tiny in-memory dataset and a simple scoring function that
counts token overlap between the user query and each passage. It returns the top
matches and a short synthesized answer.

Replace or extend this module with a ChromaDB-backed vector store for production/grading.
"""
from typing import List, Tuple
import re

# Tiny example corpus (kept small so repo stays lightweight)
CORPUS = [
    {"id": "p1", "text": "Managing oneself is about knowing your strengths and how you perform."},
    {"id": "p2", "text": "Peter Drucker advises professionals to focus on their contributions."},
    {"id": "p3", "text": "Career planning can benefit from regular review of priorities and values."},
    {"id": "p4", "text": "AI professionals should learn how to evaluate models and use evidence-based methods."},
]


def _tokens(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


def semantic_search(query: str, top_k: int = 2) -> List[Tuple[str, float, str]]:
    qtokens = set(_tokens(query))
    scores = []
    for doc in CORPUS:
        dtoks = set(_tokens(doc["text"]))
        overlap = len(qtokens & dtoks)
        score = overlap / (1 + len(dtoks))
        scores.append((doc["id"], score, doc["text"]))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:top_k]


def answer_from_corpus(query: str) -> str:
    results = semantic_search(query, top_k=3)
    if not results or results[0][1] == 0:
        return "I couldn't find relevant passages in my small local corpus. Try a different question or expand the dataset."
    summary_lines = [f"- {r[2]}" for r in results]
    return "I found these relevant passages:\n" + "\n".join(summary_lines)
