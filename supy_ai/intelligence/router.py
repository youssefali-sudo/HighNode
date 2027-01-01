"""HighNode n-1 request planner: lightweight bilingual intent routing.

This module plans work before model inference. It does not pretend to replace
the language model or provide semantic understanding by itself.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import re
import time
import unicodedata


@dataclass(frozen=True)
class Intent:
    label: str
    confidence: float
    needs_retrieval: bool
    needs_reasoning: bool


@dataclass(frozen=True)
class PipelineResult:
    normalized_query: str
    intent: Intent
    elapsed_ms: float


_RULES: tuple[tuple[str, tuple[str, ...], tuple[str, ...], bool, bool], ...] = (
    ("coding", ("code", "python", "javascript", "sql", "bug", "compiler", "كود", "برمجة", "بايثون", "خطأ برمجي"), (r"\bdef\b", "=>", "()", "{}", "class "), False, True),
    ("mathematics", ("math", "calculate", "equation", "integral", "derivative", "رياضيات", "احسب", "معادلة", "تكامل", "اشتقاق"), ("+", "=", "×", "÷", "√", "^"), False, True),
    ("science", ("physics", "chemistry", "biology", "science", "فيزياء", "كيمياء", "أحياء", "علوم", "الجاذبية", "الطاقة"), (), True, True),
    ("writing", ("write", "rewrite", "summarize", "translate", "email", "اكتب", "اعد صياغة", "لخص", "ترجم", "رسالة"), (), False, False),
    ("retrieval", ("search", "find", "source", "reference", "latest", "ابحث", "مصدر", "مراجع", "هات", "فين", "معلومة عن"), (), True, False),
)


def normalize_query(query: str) -> str:
    if not isinstance(query, str):
        raise TypeError("query_must_be_text")
    value = unicodedata.normalize("NFC", query).replace("\u0640", "")
    # Match actual control whitespace only; never strip letters from code or prose.
    value = re.sub(r"[\t\r\f\v]+", " ", value)
    return re.sub(r" {2,}", " ", value).strip()


def classify_intent(query: str) -> Intent:
    text = normalize_query(query).casefold()
    if not text:
        return Intent("conversation", 0.0, False, False)
    best: tuple[int, str, bool, bool] = (0, "conversation", False, False)
    for label, words, symbols, retrieval, reasoning in _RULES:
        score = sum(1 for word in words if word in text)
        score += sum(1 for symbol in symbols if symbol in text)
        if score > best[0]:
            best = (score, label, retrieval, reasoning)
    if best[0] == 0:
        question_markers = (
            "what ", "who ", "when ", "where ", "why ", "how ",
            "ما هو", "ما هي", "من هو", "متى", "أين", "اين", "لماذا",
            "كيف ", "اشرح لي", "عرف ", "عرّف ",
        )
        if any(marker in text for marker in question_markers) or text.endswith(("?", "؟")):
            return Intent("retrieval", 0.62, True, False)
        return Intent("conversation", 0.35, False, False)
    confidence = min(0.95, 0.55 + 0.12 * (best[0] - 1))
    return Intent(best[1], confidence, best[2], best[3])


def plan_request(query: str) -> PipelineResult:
    started = time.perf_counter()
    normalized = normalize_query(query)
    intent = classify_intent(normalized)
    return PipelineResult(normalized, intent, (time.perf_counter() - started) * 1000)


def result_to_dict(result: PipelineResult) -> dict[str, object]:
    return {
        "normalized_query": result.normalized_query,
        "intent": asdict(result.intent),
        "planner_elapsed_ms": round(result.elapsed_ms, 4),
    }
