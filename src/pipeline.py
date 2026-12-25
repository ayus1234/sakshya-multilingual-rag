"""Minimal model-agnostic scaffold. Real semantic retrieval and generation require model adapters.
Offline structured guard tests are engineering checks, not model benchmark results.
"""
from dataclasses import dataclass
from typing import Callable, Sequence

@dataclass(frozen=True)
class Passage:
    id: str
    language: str
    text: str

@dataclass(frozen=True)
class EvidenceAssessment:
    relevant_ids: tuple[str, ...]
    sufficient: bool
    conflicting: bool

@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[str, ...] = ()
    abstained: bool = False

Retriever = Callable[[str, Sequence[Passage], int], Sequence[Passage]]
Generator = Callable[[str, str, Sequence[Passage]], Answer]
Assessor = Callable[[str, Sequence[Passage]], EvidenceAssessment]
Verifier = Callable[[str, Answer, Sequence[Passage]], bool]


def run(question: str, language: str, corpus: Sequence[Passage], mode: str,
        retrieve: Retriever, generate: Generator, assess: Assessor | None = None,
        verify: Verifier | None = None, k: int = 5) -> Answer:
    if language not in ('en', 'hi') or not question.strip() or k < 1:
        raise ValueError('Invalid question, language or k')
    if mode not in ('llm', 'rag', 'multilingual', 'evidence'):
        raise ValueError('Invalid mode')
    if len({p.id for p in corpus}) != len(corpus):
        raise ValueError('Duplicate passage IDs')
    if mode == 'llm':
        return generate(question, language, ())
    candidates = [p for p in corpus if p.language == language] if mode == 'rag' else list(corpus)
    retrieved = tuple(retrieve(question, candidates, k))[:k]
    if any(p not in candidates for p in retrieved):
        raise ValueError('Retriever returned out-of-corpus passage')
    if not retrieved:
        return abstain(language)
    if mode != 'evidence':
        return generate(question, language, retrieved)
    if assess is None or verify is None:
        raise ValueError('Evidence mode requires assessor and verifier')
    assessment = assess(question, retrieved)
    selected = tuple(p for p in retrieved if p.id in assessment.relevant_ids)
    if not selected or not assessment.sufficient or assessment.conflicting:
        return abstain(language)
    answer = generate(question, language, selected)
    if answer.abstained:
        return abstain(language)
    if not answer.citations or not set(answer.citations) <= {p.id for p in selected}:
        return abstain(language)
    if not verify(question, answer, selected):
        return abstain(language)
    return answer


def abstain(language: str) -> Answer:
    return Answer('पर्याप्त विश्वसनीय साक्ष्य उपलब्ध नहीं है।' if language == 'hi' else
                  'There is insufficient consistent evidence to answer reliably.', (), True)


def recall_at_k(retrieved_ids: Sequence[str], gold_ids: Sequence[str], k: int = 5) -> float | None:
    if k < 1:
        raise ValueError('k must be positive')
    gold = set(gold_ids)
    return len(set(retrieved_ids[:k]) & gold) / len(gold) if gold else None
