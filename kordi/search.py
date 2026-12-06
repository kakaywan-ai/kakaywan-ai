"""Keyword search written from scratch (BM25). No pretrained model of any kind.

Text is lower-cased, split into words, stripped of common filler words and
reduced to a rough word stem so that "permits", "permitted" and "permit" match.
"""
from __future__ import annotations

import math
import re
from collections import Counter

STOPWORDS = set("""
a about above after again all also am an and any are as at be because been before being below
between both but by can cannot could did do does doing down during each few for from further
had has have having he her here hers him his how i if in into is it its itself just me more most
my no nor not now of off on once only or other our out over own same she should so some such
than that the their them then there these they this those through to too under until up very
was we were what when where which while who whom why will with would you your yours
tell please say know want need get give explain describe kordi hi hello hey whats thats stand stands become becomes becoming go goes going got let lets
baguio using work works working
""".split())

# Everyday words people use for terms that the documents word differently.
SYNONYMS = {
    "garbage": "waste", "trash": "waste", "rubbish": "waste", "litter": "waste", "junk": "waste",
    "home": "residential", "homes": "residential", "house": "residential", "houses": "residential",
    "household": "residential", "households": "residential",
    "plastics": "plastic", "cigarette": "smoking", "cigarettes": "smoking", "vape": "smoking",
    "fine": "penalty", "fines": "penalty", "punishment": "penalty", "penalties": "penalty",
    "illegal": "prohibited", "banned": "prohibited", "forbidden": "prohibited", "allowed": "permitted",
    "cutting": "cut", "chop": "cut", "felling": "cut", "plant": "tree", "plants": "tree",
    "weather": "climate", "pollute": "pollution", "polluting": "pollution",
    "noisy": "noise", "loud": "noise", "smell": "odor", "stink": "odor",
    "pick": "harvest", "happens": "schedule", "happen": "schedule",
}


def stem(word: str) -> str:
    w = word
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 4 and w.endswith("sses"):
        w = w[:-2]
    elif len(w) > 4 and re.search(r"(ch|sh|x|z|s)es$", w):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    if len(w) > 6 and w.endswith("ations"):
        w = w[:-3]
    if len(w) > 5 and w.endswith("ation"):
        w = w[:-3]
    for suffix in ("ing", "ed"):
        if len(w) > len(suffix) + 3 and w.endswith(suffix):
            w = w[: -len(suffix)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeioulsz":
                w = w[:-1]
            break
    if len(w) > 4 and w.endswith("e"):
        w = w[:-1]
    return w


def tokenize(text: str, expand: bool = False) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("’", "'").replace("'", ""))
    out = []
    for w in words:
        if expand:
            w = SYNONYMS.get(w, w)
        if w in STOPWORDS or len(w) < 2:
            continue
        w = stem(w)
        if w not in STOPWORDS:
            out.append(w)
    return out


class BM25:
    """Classic BM25 ranking with a small bonus for matching two-word phrases."""

    def __init__(self, documents: list[list[str]], headings: list[list[str]] | None = None,
                 k1: float = 1.5, b: float = 0.6, lead: int = 12,
                 document_ids: list[str] | None = None):
        if document_ids is not None and len(document_ids) != len(documents):
            raise ValueError("document_ids must have one id per document")
        self.k1, self.b = k1, b
        self.headings = [set(h) for h in (headings or [[] for _ in documents])]
        self.leads = [set(d[:lead]) for d in documents]
        self.docs = documents
        self.tf = [Counter(d) for d in documents]
        self.lengths = [len(d) for d in documents]
        ids = document_ids if document_ids is not None else [str(i) for i in range(len(documents))]
        unique_terms: dict[str, set[str]] = {}
        unique_lengths: dict[str, list[int]] = {}
        for doc_id, counts, length in zip(ids, self.tf, self.lengths):
            unique_terms.setdefault(doc_id, set()).update(counts)
            unique_lengths.setdefault(doc_id, []).append(length)
        self.avg_len = (
            sum(sum(lengths) / len(lengths) for lengths in unique_lengths.values())
            / max(len(unique_lengths), 1)
        )
        df: Counter = Counter()
        for terms in unique_terms.values():
            df.update(terms)
        n = len(unique_terms)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.max_idf = max(self.idf.values()) if self.idf else 1.0
        self.bigrams = [set(zip(d, d[1:])) for d in documents]

    def idf_of(self, term: str) -> float:
        """Unknown words count as very rare, so they lower the coverage score."""
        return self.idf.get(term, self.max_idf)

    def score(self, query: list[str], index: int) -> float:
        counts, length = self.tf[index], self.lengths[index]
        total = 0.0
        for term in set(query):
            f = counts.get(term, 0)
            if f:
                norm = f + self.k1 * (1 - self.b + self.b * length / self.avg_len)
                total += self.idf[term] * f * (self.k1 + 1) / norm
        for term in set(query):
            if term in self.headings[index]:      # the section title names the topic
                total += 0.8 * self.idf_of(term)
            if term in self.leads[index]:         # passage opens with the topic (definitions, titles)
                total += 0.6 * self.idf_of(term)
        for pair in set(zip(query, query[1:])):
            if pair in self.bigrams[index]:
                total += 0.75 * (self.idf_of(pair[0]) + self.idf_of(pair[1])) / 2
        return total

    def coverage(self, query: list[str], index: int) -> float:
        """Share of the question's (idf-weighted) words that the passage contains."""
        terms = set(query)
        if not terms:
            return 0.0
        have = sum(self.idf_of(t) for t in terms if t in self.tf[index])
        return have / sum(self.idf_of(t) for t in terms)

    def rank(self, query: list[str], top: int = 5):
        results = [(self.score(query, i), i) for i in range(len(self.docs))]
        results = [r for r in results if r[0] > 0]
        results.sort(reverse=True)
        return results[:top]
