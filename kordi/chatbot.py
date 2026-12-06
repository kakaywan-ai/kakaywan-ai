"""Kordi: answers a question by looking it up in the knowledge dictionary.

Nothing is generated. Trigger metadata helps find a matching FAQ, but is never
returned. Replies are copied word for word from the selected processed data file.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import build_kb
from .categories import DATA, DESCRIPTION, DUTIES, HAZARDS, OVERVIEW, PENALTIES, PROGRAMS, RULES
from .search import BM25, STOPWORDS, tokenize
from .safety import detect_safety_category

ROOT = Path(__file__).resolve().parent.parent
KB_PATH = ROOT / "data" / "knowledge_base.json"
SOURCE_PATH = build_kb.SOURCE

TOPIC_SHARE = 0.4        # how much of the question the topic heading must name
UNKNOWN_WORD_COVERAGE = 0.6   # if a question has a word the documents never use, the rest must be present
ALL_WORDS_COVERAGE = 0.9
STRONG_SCORE = 20.0     # a passage this strong needs no topic match
KEY_TERM_SHARE = 0.6    # a word is "specific" if its rarity is this close to the question's rarest word
MIN_COVERAGE = 0.34     # share of the question's (idf-weighted) words a passage must contain
MIN_SCORE = 2.0         # minimum BM25 score
MAX_QUESTION_CHARS = 500
MAX_PARTS = 5           # a message can hold at most this many questions
FAMILY_MIN_ROOT = 4     # the shared root must have at least this many letters
FAMILY_SUFFIXES = ("ers", "er", "or", "ist", "ism", "al", "ial", "ive", "iv", "ity", "ly", "ic", "ical",
                   "ion", "ment", "ant", "ent", "ance", "ence", "ize", "iz", "ous", "ful", "ness", "able", "ible", "ary", "ory")
FAMILY_MAX_SIZE = 5
MIN_TYPO_LEN = 5        # shorter words are never "corrected"
SUGGEST_MAX_TOPICS = 12  # suggestions use only fairly specific topic words
ANCHOR_MAX_TOPICS = 60  # a topic word used in more headings than this is too generic to count
SCOPE_MIN_SHARE = 0.4   # share of the question's words that must name a dictionary topic
HEADING_WEIGHT = 2      # section titles count double when matching
DEFINITION_BONUS = 3.0  # "what is X?" prefers passages that define X
DEFINITION_QUESTION = re.compile(r"^\s*(what\s+(is|are|was|were)\b|what['’]s\b|define\b|meaning of\b|what does .* mean|tell me about\b|about\b|describe\b|explain\b)", re.I)
LIST_QUESTION = re.compile(r"^\s*(?:list\b|which\b|name\b|what\s+are\s+the\b|what\s+are\s+\w+s?\s+(?:in|around|near|for)\b)", re.I)
LIST_ITEM_LINE = re.compile(r"^\s*(?:[-*]\s+|\d+[.)]\s+|[a-z][.)]\s+)", re.I)
LIST_INTRO = re.compile(r"\b(?:include|including|following|such as)\b", re.I)
FOLLOWUP_QUESTION = re.compile(r"^\s*(?:what|how)\s+about\b", re.I)
WASTE_ACTION_QUESTION = re.compile(r"^\s*what\s+(?:does|do)\s+.+?\s+do\s+with\b", re.I)
HOW_TO_QUESTION = re.compile(r"^\s*how\s+(?:do|can|should|may)\s+(?:i|we|you|one)\b", re.I)
LOCATION_QUESTION = re.compile(r"^\s*where\b", re.I)
WASTE_ACTION_CUES = {
    "manag", "program", "plan", "collect", "collector", "collection",
    "dispos", "dispose", "disposal", "recycl", "recovery", "recover",
    "reduction", "reduc", "segregat", "segregation", "compost",
    "prevention", "prevent", "transport",
}
LOCAL_WASTE_ACTION_CUES = {"collection", "collect", "pick", "point", "litter", "dump", "segregat"}
RESIDENTIAL_WASTE_CUES = {"segregat", "storag"}
DIRECT_RULE_CUES = re.compile(r"\b(?:prohibited|shall not|must not|only under|conditions when|unless)\b", re.I)
LOCATION_CUES = {"locat", "situat", "address", "coordinat", "where", "downtown"}
PERMISSION_QUESTION = re.compile(r"(?<!how )\b(can|may|could)\s+(i|we|you|one|anyone)\b|\b(allowed|permitted|legal|illegal|prohibited|against the law)\b", re.I)
PERMISSION_CUES = {"prohibit", "unlawful", "penalti", "violat", "ban", "permit"}
STUB_CHARS = 40         # passages shorter than this, or ending in a colon, are headings, not answers
TABLE_FACTOR = 0.35
DATA_QUESTION = re.compile(r"\b(table|data|how (many|much|high|long|far)|number of|amount|average|measure|level|area|hectares?|budget|percent(age)?|total)\b", re.I)
STUB_FACTOR = 0.4
RULE_BONUS = 4.0        # "can I...?" prefers passages that state a rule
FAQ_MATCH_BONUS = 20.0  # an exact FAQ question should outrank unrelated source passages
FAQ_TRIGGER_BONUS = 4.0
INTENTS = [   # words in the question -> the section that most likely holds the answer
    (PENALTIES, re.compile(r"\b(penalt\w*|fines?|fined|fees?|costs?|price|how much|charges?|pay|payment)\b", re.I)),
    (RULES, re.compile(r"\b(rules?|prohibit\w*|permits?|allowed|bans?|banned|regulat\w*|requirements?|ordinances?|laws?|polic\w+|illegal|must)\b", re.I)),
    (DUTIES, re.compile(r"\b(who|in charge|responsible|duties|duty|functions?|manages?|managed|office|committee|authority|mandate)\b", re.I)),
    (PROGRAMS, re.compile(r"\b(programs?|projects?|plans?|actions?|doing|initiatives?|activities|strateg\w+|objectives?)\b", re.I)),
    (HAZARDS, re.compile(r"\b(hazards?|floods?|landslides?|earthquakes?|risks?|vulnerab\w*|typhoons?|drought|disasters?)\b", re.I)),
]
CATEGORY_FACTOR = 2.0    # entries filed under the section the question points to rank higher
DEFINITION_CUES = {"refer", "mean", "defin", "creat", "establish", "known"}   # refers to / means / hereby created
SCHEDULE_QUESTION = re.compile(r"\b(when|what time|what day|schedule|how often|happen)\b", re.I)
SCHEDULE_CUES = ("specific date and hour", "collection schedule", "collection period", "scheduled and announced")
PLASTIC_RULE_CUES = ("selling plastic bags", "low quality plastic bags", "packaging materials")
WHY_QUESTION = re.compile(r"^\s*why\b", re.I)
EXPLANATION_CUES = ("because", "reason", "in order to", "to protect", "to improve", "help", "contribute")

FALLBACK = (
    "I couldn't find supporting information for that in the sources currently "
    "available. Try rephrasing it or asking about a topic covered by the sources."
)
OUT_OF_SCOPE = (
    "That question isn't about this project. I only answer questions about Baguio "
    "City's environment, waste, trees, parks and climate action, using the sources "
    "currently available."
)
GREETING_REPLY = (
    "Hi! I'm Kordi. I can help with questions about Baguio City's environment, "
    "waste, trees, parks, and climate action."
)
GREETING = re.compile(
    r"^(?:hi|hello|hey|good morning|good afternoon|good evening|"
    r"how are you(?: doing)?)(?:\s+kordi)?[.!?,\s]*$",
    re.IGNORECASE,
)
SELF_HARM_REPLY = (
    "You matter, and I'm sorry you're going through this. Please reach out to "
    "someone you trust. In Baguio, call the BGH Crisis Hotline at 0917-701-2647 "
    "; if you are in immediate danger, call 911. When you're ready, "
    "I can help with factual questions about Baguio's environment, parks, trees, and waste."
)
CONTENT_BOUNDARY_REPLY = (
    "I'm here to help, and we can keep the conversation respectful. I can answer "
    "factual questions about Baguio's environment, parks, trees, and waste."
)


@dataclass
class Entry:
    id: str
    document: str      # full document title
    source: str        # tag in the source, e.g. "Environment Code, Article 4, Section 5"
    topic: str         # the dictionary key (heading) the entry sits under
    topic_line: int    # line of that heading in the source
    line: int          # line of the "* [source]" marker in the source
    text: str
    category: str = "Overview"   # the section it is filed under (Description, Rules, ...)


@dataclass
class Answer:
    entries: list[Entry] = field(default_factory=list)   # best match first
    message: str = ""                                     # set when nothing is returned
    question: str = ""                                    # the part of the message this answers
    out_of_scope: bool = False

    @property
    def found(self) -> bool:
        return bool(self.entries)


class Kordi:
    def __init__(self, kb_path: Path = KB_PATH, source_path: Path | None = None):
        self.source_path = Path(source_path) if source_path is not None else build_kb.resolve_source()
        self.raw = build_kb.read_source(self.source_path)
        self.lines = self.raw.split("\n")
        kb_path = Path(kb_path)
        try:
            source_name = self.source_path.relative_to(ROOT).as_posix()
        except ValueError:
            source_name = str(self.source_path)
        source_hash = hashlib.sha256(self.raw.encode("utf-8")).hexdigest()
        kb = None
        if kb_path.is_file():
            cached = json.loads(kb_path.read_text(encoding="utf-8"))
            meta = cached.get("meta", {})
            entry_count = sum(len(entries) for entries in cached.get("topics", {}).values())
            if (meta.get("source_file") == source_name
                    and meta.get("source_sha256") == source_hash
                    and meta.get("entries") == entry_count):
                build_kb.verify(cached, self.raw)
                kb = cached
        if kb is None:
            kb = build_kb.build(self.raw, source_file=source_name)
            kb_path.parent.mkdir(parents=True, exist_ok=True)
            kb_path.write_text(json.dumps(kb, ensure_ascii=False, indent=1), encoding="utf-8")
        self.entries: list[Entry] = []
        self.aliases_by_topic: dict[str, str] = {}
        for topic, units in kb["topics"].items():
            for u in units:
                if u["source"].startswith("FAQ triggers,"):
                    self.aliases_by_topic[topic] = u["text"]
                    continue
                self.entries.append(Entry(u["id"], u["document"], u["source"], topic,
                                          u["topic_line"], u["line"], u["text"], u.get("category") or "Overview"))
        self.by_id = {e.id: e for e in self.entries}
        self.faq_entries_by_id = {
            e.source.partition(",")[2].strip(): e
            for e in self.entries
            if e.source.startswith("FAQ answer,")
        }
        self.index_of = {e.id: i for i, e in enumerate(self.entries)}
        self.trigger_phrases_by_topic: dict[str, set[str]] = {}
        self.trigger_phrase_topics: dict[str, set[str]] = {}
        for topic, aliases in self.aliases_by_topic.items():
            trigger_text = self.faq_trigger_text(aliases)
            phrases = {
                self.normalize_phrase(phrase)
                for phrase in trigger_text.split(",")
                if self.normalize_phrase(phrase)
            }
            self.trigger_phrases_by_topic[topic] = phrases
            for phrase in phrases:
                self.trigger_phrase_topics.setdefault(phrase, set()).add(topic)
        self.faq_intents_by_topic = {
            topic: {
                label for label, pattern in INTENTS
                if pattern.search(self.faq_trigger_text(aliases))
            }
            for topic, aliases in self.aliases_by_topic.items()
        }
        raw_tokens = [
            (tokenize(e.text, expand=True),
             tokenize(e.topic, expand=True)
             + tokenize(self.faq_search_text(self.aliases_by_topic.get(e.topic, "")), expand=True))
            for e in self.entries
        ]
        self.related = self._related_words(raw_tokens)      # "tourist" ~ "tourism", "adopt" ~ "adopter"
        indexed, headings = [], []
        for text_tokens, heading in raw_tokens:
            heading = [self.norm(t) for t in heading]
            indexed.append([self.norm(t) for t in text_tokens] + heading * HEADING_WEIGHT)
            headings.append(heading)
        document_ids = [
            f"{entry.source}\0{' '.join(entry.text.split())}"
            for entry in self.entries
        ]
        self.index = BM25(indexed, headings, document_ids=document_ids)
        self.defines = [bool(DEFINITION_CUES & set(tokens[:25])) for tokens in indexed]
        # Everything below comes from the dictionary itself; no word list is typed in.
        self._topic_cache: dict[str, set[str]] = {}
        self.vocab = set().union(*[set(t) for t in indexed])
        self.topic_df: dict[str, int] = {}
        for topic in {e.topic for e in self.entries}:
            terms = tokenize(topic, expand=True) + tokenize(
                self.faq_search_text(self.aliases_by_topic.get(topic, "")), expand=True
            )
            for w in {self.norm(t) for t in terms}:
                self.topic_df[w] = self.topic_df.get(w, 0) + 1
        for doc in {e.document for e in self.entries} | {e.source.split(",")[0] for e in self.entries}:
            for w in {self.norm(t) for t in tokenize(doc, expand=True)}:
                self.topic_df.setdefault(w, 1)
        self.topic_words = set(self.topic_df)
        self.by_first: dict[str, list[str]] = {}
        for w in self.topic_words:
            self.by_first.setdefault(w[0], []).append(w)


    # ---- word families, learned from the dictionary's own vocabulary ----
    @staticmethod
    def _related_words(raw_tokens) -> dict[str, str]:
        """Join words that are the same root plus a common ending ("tourist"/"tourism",
        "adopt"/"adopter") into one family, represented by the family's commonest word.
        Only words that really occur in the documents are joined."""
        df: dict[str, int] = {}
        for text_tokens, heading in raw_tokens:
            for w in set(text_tokens) | set(heading):
                df[w] = df.get(w, 0) + 1
        words = [w for w in df if w.isalpha() and len(w) >= FAMILY_MIN_ROOT]
        roots: dict[str, set[str]] = {}
        for w in words:
            roots.setdefault(w, set()).add(w)
            for suffix in FAMILY_SUFFIXES:
                if w.endswith(suffix) and len(w) - len(suffix) >= FAMILY_MIN_ROOT:
                    roots.setdefault(w[: -len(suffix)], set()).add(w)
        parent = {w: w for w in words}

        def find(w):
            while parent[w] != w:
                parent[w] = parent[parent[w]]
                w = parent[w]
            return w

        for members in roots.values():
            members = sorted(members)
            for other in members[1:]:
                parent[find(other)] = find(members[0])
        families: dict[str, list[str]] = {}
        for w in words:
            families.setdefault(find(w), []).append(w)
        rep: dict[str, str] = {}
        for members in families.values():
            if 1 < len(members) <= FAMILY_MAX_SIZE:
                best = max(members, key=lambda m: (df[m], -len(m)))
                for m in members:
                    rep[m] = best
        return rep

    def norm(self, term: str) -> str:
        return self.related.get(term, term)

    # ---- typo tolerance (edit distance against words from the dictionary) ----
    @staticmethod
    def edit_distance(a: str, b: str) -> int:
        """Damerau-Levenshtein: a swapped pair of letters counts as one mistake."""
        d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i in range(len(a) + 1):
            d[i][0] = i
        for j in range(len(b) + 1):
            d[0][j] = j
        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                cost = 0 if a[i - 1] == b[j - 1] else 1
                d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
                if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                    d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
        return d[-1][-1]

    def fix(self, term: str) -> str:
        """Replace a word the documents never use with the closest topic word."""
        if term in self.vocab or len(term) < MIN_TYPO_LEN or not term.isalpha():
            return term
        limit = 1 if len(term) < 8 else 2
        best = None
        for cand in self.by_first.get(term[0], ()):
            if abs(len(cand) - len(term)) > max(limit, 2):
                continue
            dist = self.edit_distance(term, cand)
            cut_off = len(term) >= 6 and len(cand) >= 4 and (term.startswith(cand) or cand.startswith(term))
            if dist <= limit or (dist <= 2 and cut_off):          # "burnin" is a cut-off "burning"
                key = (dist, -self.topic_df[cand])
                if best is None or key < best[0]:
                    best = (key, cand)
        return best[1] if best else term

    def query_terms(self, question: str) -> list[str]:
        terms = []
        for token in tokenize(question, expand=True):
            normalized = self.norm(token)
            terms.append(normalized if normalized in self.vocab else self.norm(self.fix(normalized)))
        return terms

    # ---- one message may hold several questions ----
    @staticmethod
    def split_message(message: str) -> list[str]:
        parts = [p.strip(" \t\n.,!") for p in re.split(r"[?/;\n]+", message)]
        parts = [p for p in parts if p]
        out, lead = [], None
        for p in parts:
            m = DEFINITION_QUESTION.match(p)
            if m:
                lead = "what is"
            elif lead and len(p.split()) <= 3:
                p = f"{lead} {p}"           # a bare term after \"What is...\" means \"What is <term>\"
            out.append(p)
        return out or [message.strip()]

    def ask_many(self, message: str, context: str | None = None) -> list[Answer]:
        message = message.strip()
        if not message:
            return [Answer(message="Please type a question.")]
        if len(message) > MAX_QUESTION_CHARS:
            return [Answer(message=f"Please keep your question under {MAX_QUESTION_CHARS} characters.")]
        safety_category = detect_safety_category(message)
        if safety_category == "self_harm":
            return [Answer(message=SELF_HARM_REPLY)]
        if safety_category:
            return [Answer(message=CONTENT_BOUNDARY_REPLY)]
        parts = self.split_message(message)[:MAX_PARTS]
        return [self.ask(p, context=context) for p in parts]

    def topic_tokens(self, topic: str) -> set[str]:
        cached = self._topic_cache.get(topic)
        if cached is None:
            terms = tokenize(topic, expand=True) + tokenize(
                self.faq_search_text(self.aliases_by_topic.get(topic, "")), expand=True
            )
            cached = self._topic_cache[topic] = {self.norm(t) for t in terms}
        return cached

    def topic_share(self, query: list[str], topic: str) -> float:
        """Share of the question's (rarity-weighted) words that the topic heading names."""
        terms = set(query)
        total = sum(self.index.idf_of(t) for t in terms)
        named = sum(self.index.idf_of(t) for t in terms & self.topic_tokens(topic))
        return named / total if total else 0.0

    def key_terms(self, query: list[str]) -> set[str]:
        """The question's most specific words: the rarest ones the documents contain."""
        known = {t for t in query if t in self.vocab}
        if not known:
            return set()
        top = max(self.index.idf_of(t) for t in known)
        return {t for t in known if self.index.idf_of(t) >= KEY_TERM_SHARE * top}

    @staticmethod
    def normalize_phrase(text: str) -> str:
        return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))

    @staticmethod
    def faq_trigger_text(aliases: str) -> str:
        trigger_text = aliases.partition("Questions:")[0]
        label, separator, content = trigger_text.partition(":")
        return content if separator and label.strip().casefold() == "triggers" else trigger_text

    @staticmethod
    def faq_search_text(aliases: str) -> str:
        return aliases.partition("Related:")[0]

    @staticmethod
    def faq_questions(aliases: str) -> list[str]:
        question_text = aliases.partition("Questions:")[2].partition("Related:")[0]
        return [phrase.strip() for phrase in re.split(r"(?<=[?.!])\s+", question_text) if phrase.strip()]

    @staticmethod
    def faq_related_ids(aliases: str) -> list[str]:
        related_text = aliases.partition("Related:")[2]
        return re.findall(r"\b[A-Z]+-\d+\b", related_text)

    def faq_question_match(self, entry: Entry, question: str) -> bool:
        if not entry.source.startswith("FAQ answer,"):
            return False
        aliases = self.aliases_by_topic.get(entry.topic, "")
        requested = self.normalize_phrase(question)
        if not requested:
            return False
        for phrase in self.faq_questions(aliases):
            candidate = self.normalize_phrase(phrase)
            if requested == candidate:
                return True
        return False

    def suggest_followups(self, entry: Entry, question: str, limit: int = 3) -> list[str]:
        """Return up to three related questions that the local dictionary can answer."""
        limit = max(0, min(limit, 3))
        if not limit:
            return []
        requested = self.normalize_phrase(question)
        candidates: list[tuple[str, Entry]] = []
        aliases = self.aliases_by_topic.get(entry.topic, "")
        if entry.source.startswith("FAQ answer,"):
            for faq_id in self.faq_related_ids(aliases):
                related = self.faq_entries_by_id.get(faq_id)
                if related:
                    candidates.extend((text, related) for text in self.faq_questions(
                        self.aliases_by_topic.get(related.topic, "")
                    ))
            candidates.extend((text, entry) for text in self.faq_questions(aliases))
        else:
            ignored_terms = {"refer", "mean", "unit", "generally", "employ", "express"}
            entry_terms = {
                self.norm(term) for term in tokenize(entry.text, expand=True)
            } - STOPWORDS - ignored_terms
            related_entries = []
            for candidate in self.entries:
                if (candidate.id == entry.id or candidate.document != entry.document
                        or candidate.source != entry.source or candidate.topic == entry.topic):
                    continue
                candidate_terms = {
                    self.norm(term) for term in tokenize(candidate.text, expand=True)
                } - STOPWORDS - ignored_terms
                overlap = entry_terms & candidate_terms
                if overlap:
                    weight = sum(self.index.idf_of(term) for term in overlap)
                    related_entries.append((weight, candidate))
            for _, candidate in sorted(related_entries, reverse=True, key=lambda item: item[0]):
                candidates.append((f"What is {candidate.topic}?", candidate))

        suggestions: list[str] = []
        seen: set[str] = set()
        for text, expected in candidates:
            normalized = self.normalize_phrase(text)
            if normalized == requested or normalized in seen:
                continue
            answer = self.ask(text)
            if answer.found and answer.entries[0].topic == expected.topic:
                suggestions.append(text)
                seen.add(normalized)
                if len(suggestions) == limit:
                    break
        return suggestions

    def faq_trigger_phrase_match(self, entry: Entry, question: str) -> bool:
        if not entry.source.startswith("FAQ answer,"):
            return False
        phrase = self.normalize_phrase(question)
        return (
            phrase in self.trigger_phrases_by_topic.get(entry.topic, set())
            and self.trigger_phrase_topics.get(phrase) == {entry.topic}
        )

    def faq_trigger_match(self, entry: Entry, query: list[str]) -> bool:
        if not entry.source.startswith("FAQ answer,"):
            return False
        triggers = self.faq_trigger_text(self.aliases_by_topic.get(entry.topic, ""))
        trigger_terms = {self.norm(term) for term in tokenize(triggers, expand=True)}
        query_terms = set(query)
        total = sum(self.index.idf_of(term) for term in query_terms)
        overlap = query_terms & trigger_terms
        matched = sum(self.index.idf_of(term) for term in overlap)
        return bool(len(overlap) >= 2 and total and matched / total >= ALL_WORDS_COVERAGE
                    and self.key_terms(query) & trigger_terms)

    def suggest(self, query: list[str], how_many: int = 3) -> str:
        """After a miss, name dictionary topics that share words with the question."""
        asked = {t for t in query if t in self.topic_words and self.topic_df[t] <= SUGGEST_MAX_TOPICS}
        if not asked:
            return ""
        scored = {}
        for topic in {e.topic for e in self.entries}:
            overlap = len(asked & self.topic_tokens(topic))
            if overlap:
                scored[topic] = (-overlap, len(topic))
        best = sorted(scored, key=scored.get)[:how_many]
        return ("\n\nTopics you could ask about: " + "; ".join(best) + ".") if best else ""

    # ---- is the question about this project at all? ----
    def in_scope(self, query: list[str]) -> bool:
        """A project question is mostly made of words that name dictionary topics.
        Words the documents never use, and generic words, count against it."""
        terms = set(query)
        if not terms:
            return False
        anchors = [t for t in terms if t in self.topic_words and self.topic_df[t] <= ANCHOR_MAX_TOPICS]
        return len(anchors) / len(terms) > SCOPE_MIN_SHARE

    def ask(self, question: str, how_many: int = 3, context: str | None = None) -> Answer:
        question = question.strip()
        if not question:
            return Answer(message="Please type a question.")
        if len(question) > MAX_QUESTION_CHARS:
            return Answer(message=f"Please keep your question under {MAX_QUESTION_CHARS} characters.")
        safety_category = detect_safety_category(question)
        if safety_category == "self_harm":
            return Answer(message=SELF_HARM_REPLY)
        if safety_category:
            return Answer(message=CONTENT_BOUNDARY_REPLY, question=question)
        if GREETING.fullmatch(question):
            return Answer(message=GREETING_REPLY, question=question)
        if FOLLOWUP_QUESTION.match(question) and not context:
            return Answer(message=FALLBACK, question=question)
        query = self.query_terms(question)
        contextual_followup = bool(context and FOLLOWUP_QUESTION.match(question))
        if contextual_followup:
            inherited = self.key_terms(self.query_terms(context))
            query = list(dict.fromkeys(query + sorted(inherited)))
        wanted = {label for label, rx in INTENTS if rx.search(question)}
        asks_for_permission = bool(PERMISSION_QUESTION.search(question))
        wants_rule = asks_for_permission
        asks_for_list = bool(LIST_QUESTION.match(question)) and not bool(
            wanted & {RULES, PENALTIES}
        )
        if asks_for_permission:
            wanted.add(RULES)
        wants_definition = bool(DEFINITION_QUESTION.match(question)) and not asks_for_list
        asks_for_data = bool(DATA_QUESTION.search(question))
        asks_for_how_to = bool(HOW_TO_QUESTION.match(question))
        asks_for_location = bool(LOCATION_QUESTION.match(question))
        asks_for_schedule = bool(SCHEDULE_QUESTION.search(question))
        asks_why = bool(WHY_QUESTION.search(question))
        asks_for_waste_action = bool(WASTE_ACTION_QUESTION.match(question) and "wast" in query)
        asks_for_local_waste = "wast" in query and len(set(query) - {"wast"}) > 0
        asks_for_residential_waste = bool(
            contextual_followup and "wast" in query and "residential" in query
        )
        if asks_for_data:
            wanted.add(DATA)
        if wants_definition and not wanted:
            wanted.add(DESCRIPTION)
        intent_words = {
            self.norm(term)
            for _, pattern in INTENTS
            for match in pattern.finditer(question)
            for term in tokenize(match.group(0))
        }

        def adjusted(score: float, i: int) -> float:
            coverage = self.index.coverage(query, i)
            score *= 0.6 + 0.4 * coverage
            if wants_definition and self.defines[i] and set(query) & self.index.leads[i]:
                score += DEFINITION_BONUS
            if wants_rule:
                score = score + RULE_BONUS if PERMISSION_CUES & set(self.index.docs[i]) else score * 0.7
            entry = self.entries[i]
            intent_matches = {entry.category}
            if entry.source.startswith("FAQ answer,"):
                intent_matches.update(self.faq_intents_by_topic.get(entry.topic, set()))
            if wanted and wanted & intent_matches:
                score *= CATEGORY_FACTOR
                if entry.source.startswith("FAQ answer,"):
                    trigger_terms = {
                        self.norm(term)
                        for term in tokenize(self.faq_trigger_text(
                            self.aliases_by_topic.get(entry.topic, "")
                        ), expand=True)
                    }
                    if intent_words & trigger_terms:
                        score += FAQ_MATCH_BONUS
            elif wanted and entry.source.startswith("FAQ answer,"):
                score *= 0.55
            text = self.entries[i].text.strip()
            lowered = text.lower()
            if asks_for_list and self.is_list_passage(text):
                score += 4.0
                if self.list_intro_matches_query(text, query):
                    score += 12.0
            passage_terms = set(self.index.docs[i])
            if asks_for_waste_action:
                score += min(4.0 * len(WASTE_ACTION_CUES & passage_terms), 20.0)
                if self.entries[i].category in {PROGRAMS, RULES, DUTIES}:
                    score += 10.0
                elif self.entries[i].category == DESCRIPTION:
                    score *= 0.35
            if asks_for_local_waste:
                score += self.local_waste_action_score(text, query)
            if asks_for_residential_waste and re.search(r"\b[a-z]\.\s*residential areas\b", lowered):
                score += 8.0 + 4.0 * len(RESIDENTIAL_WASTE_CUES & passage_terms)
            if wants_rule and DIRECT_RULE_CUES.search(lowered):
                score += 10.0
            if asks_for_how_to and self.entries[i].category == DESCRIPTION:
                score *= 0.25
            if asks_for_schedule:
                if "specific date and hour" in lowered:
                    score += 24.0
                elif any(cue in lowered for cue in SCHEDULE_CUES[1:]):
                    score += 8.0
            if RULES in wanted and "plastic" in query and any(cue in lowered for cue in PLASTIC_RULE_CUES):
                score += 10.0
            if asks_why and any(cue in lowered for cue in EXPLANATION_CUES):
                score += 4.0
            if self.faq_question_match(self.entries[i], question):
                score += FAQ_MATCH_BONUS
            elif self.faq_trigger_phrase_match(self.entries[i], question):
                score += FAQ_MATCH_BONUS
            elif self.faq_trigger_match(self.entries[i], query):
                score += FAQ_TRIGGER_BONUS
            if not asks_for_data and "table" in self.entries[i].source.lower():
                score *= TABLE_FACTOR         # a data-table row is a poor answer to a general question
            if re.match(r"^[a-z]\.\s", text):
                score *= STUB_FACTOR          # \"l. All surrounding ridge lines...\" is one item of a list
            if len(text) < STUB_CHARS or text.endswith(":"):
                score *= STUB_FACTOR          # a bare heading or list title is a poor answer
            return score

        ranked = sorted(
            ((adjusted(score, i), i) for score, i in self.index.rank(
                query, top=100 if wanted and not asks_for_permission else 60
            )),
            reverse=True,
        )
        hits = [
            self.entries[i]
            for score, i in ranked
            if score >= MIN_SCORE and self.index.coverage(query, i) >= MIN_COVERAGE
            and not self.is_source_metadata(self.entries[i])
        ]
        # The file repeats some passages (a heading under one topic, the full text under
        # another). Show the fullest copy first.
        for k, h in enumerate(hits[:how_many]):
            fuller = [x for x in hits if x.text[:60] == h.text[:60] and len(x.text) > len(h.text)]
            if fuller:
                hits[k] = max(fuller, key=lambda x: len(x.text))
        seen, unique = set(), []
        for h in hits:
            key = " ".join(h.text.split())
            if key not in seen:
                seen.add(key); unique.append(h)
        hits = unique[:how_many]
        # A passage only counts if its topic names one of the question's specific words.
        # Otherwise the match is a coincidence of everyday words ("president", "open", "time").
        if wants_rule:
            # "Can I...?" wants the rule: passages that prohibit or permit come first.
            ruled = [h for h in hits if PERMISSION_CUES & set(tokenize(h.text))]
            hits = ruled + [h for h in hits if h not in ruled]
        # Words that only say what kind of answer is wanted ("who is in charge", "how much")
        # point to a section; they do not name the topic, so the topic check ignores them.
        gate_query = [t for t in query if t not in intent_words] or query
        key = self.key_terms(gate_query) or self.key_terms(query)
        top_score = {h.id: sc for sc, h in ((s_, self.entries[i]) for s_, i in ranked)}

        def trusted(h: Entry) -> bool:
            index = self.index_of[h.id]
            cov = self.index.coverage(query, index)
            passage_terms = set(self.index.docs[index])
            faq_match = (
                self.faq_question_match(h, question)
                or self.faq_trigger_phrase_match(h, question)
            )
            if asks_for_list and h.source.startswith("FAQ answer,") and not faq_match:
                return False
            if h.source.startswith("FAQ answer,") and not faq_match:
                triggers = self.faq_trigger_text(self.aliases_by_topic.get(h.topic, ""))
                trigger_terms = {self.norm(term) for term in tokenize(triggers, expand=True)}
                if len(set(query) & trigger_terms) < 2:
                    return False
            if asks_for_location and not faq_match and not self.has_direct_location_evidence(h.text, query):
                return False
            faq_rule_match = RULES in self.faq_intents_by_topic.get(h.topic, set())
            if wants_rule and not faq_match and h.category not in {RULES, PENALTIES} and not faq_rule_match:
                return False
            if asks_for_how_to and not faq_match and h.category == DESCRIPTION:
                return False
            if faq_match:
                return True
            if asks_for_permission:
                anchors = set(gate_query) & self.topic_words
                if anchors and not anchors <= passage_terms:
                    return False
            entry_intents = {h.category}
            if h.source.startswith("FAQ answer,"):
                entry_intents.update(self.faq_intents_by_topic.get(h.topic, set()))
            if wanted & entry_intents and key & passage_terms and cov >= MIN_COVERAGE:
                return True
            if (asks_for_list and self.is_list_passage(h.text)
                    and key & passage_terms and cov >= MIN_COVERAGE):
                return True
            if (asks_for_schedule and "specific date and hour" in h.text.lower()
                    and cov >= 0.8):
                return True
            if key and key <= passage_terms and cov >= ALL_WORDS_COVERAGE:
                return True                                   # the passage itself contains the specific question terms
            if key & self.topic_tokens(h.topic):
                return True                                   # topic names the rarest word asked
            if cov >= ALL_WORDS_COVERAGE and max(self.topic_share(gate_query, h.topic), self.topic_share(query, h.topic)) >= TOPIC_SHARE:
                return True                                   # topic names much of the question, passage has it all
            return top_score.get(h.id, 0) >= STRONG_SCORE and cov >= ALL_WORDS_COVERAGE

        unknown = [t for t in set(query) if t not in self.vocab and len(t) >= 4 and t.isalpha()]
        hits = [h for h in hits if trusted(h)
                and (not unknown or self.index.coverage(query, self.index_of[h.id]) >= UNKNOWN_WORD_COVERAGE)]
        hits = hits[:how_many]
        if hits:
            return Answer(entries=hits, question=question)
        if not self.in_scope(query):
            return Answer(message=OUT_OF_SCOPE, question=question, out_of_scope=True)
        return Answer(message=FALLBACK + self.suggest(query), question=question)

    @staticmethod
    def is_source_metadata(entry: Entry) -> bool:
        text = entry.text.strip()
        lowered = text.lower()
        if any(marker in lowered for marker in (
                "full text-only version", "images and maps omitted", "tables converted to text lines")):
            return True
        title = re.sub(r"^\s*\d+(?:\.\d+)*\.?\s*", "", text, count=1)
        return " ".join(title.rstrip(".").split()).casefold() == " ".join(entry.topic.split()).casefold()

    @staticmethod
    def has_direct_location_evidence(text: str, query: list[str]) -> bool:
        entities = set(query) - LOCATION_CUES
        if not entities:
            return False
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            tokens = tokenize(sentence, expand=True)
            entity_positions = [i for i, token in enumerate(tokens) if token in entities]
            location_positions = [i for i, token in enumerate(tokens) if token in LOCATION_CUES]
            if any(abs(entity - location) <= 8
                   for entity in entity_positions for location in location_positions):
                return True
        return False

    @staticmethod
    def local_waste_action_score(text: str, query: list[str]) -> float:
        entities = set(query) - {"wast", "baguio", "city"}
        if not entities:
            return 0.0
        best = 0
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            terms = set(tokenize(sentence, expand=True))
            if "wast" in terms and entities & terms:
                best = max(best, len(LOCAL_WASTE_ACTION_CUES & terms))
        return min(4.0 * best, 12.0)

    @staticmethod
    def is_list_passage(text: str) -> bool:
        lines = text.splitlines()
        if any(LIST_ITEM_LINE.match(line) for line in lines):
            return True
        for line in lines:
            for match in LIST_INTRO.finditer(line):
                tail = line[match.end():].split(".", 1)[0]
                items = re.split(r",|\s+(?:and|or)\s+", tail)
                named_items = [
                    item for item in items
                    if re.match(r"\s*(?:the\s+)?[A-Z][A-Za-z0-9'’&/-]+(?:\s+[A-Z][A-Za-z0-9'’&/-]+)", item)
                ]
                if len(named_items) >= 2:
                    return True
        return False

    @staticmethod
    def list_intro_matches_query(text: str, query: list[str]) -> bool:
        for line in text.splitlines():
            for match in LIST_INTRO.finditer(line):
                prefix = line[max(0, match.start() - 100):match.start()]
                if set(query) & set(tokenize(prefix, expand=True)):
                    return True
        return False

    @staticmethod
    def format_list_answer(question: str, text: str) -> str:
        if not LIST_QUESTION.match(question) or any(
                re.match(r"^\s*(?:[-*]\s+|\d+[.)]\s+)", line) for line in text.splitlines()):
            return text

        candidates = []
        for match in LIST_INTRO.finditer(text):
            tail = text[match.end():].split(".", 1)[0]
            items = [
                item.strip().rstrip(";")
                for item in re.split(r",\s*(?:and\s+)?|\s+(?:and|or)\s+", tail)
            ]
            named_items = [
                item for item in items
                if re.match(r"^\s*(?:the\s+)?[A-Z][A-Za-z0-9'’&/-]+", item)
            ]
            if len(named_items) < 2:
                continue
            boundary = max(text.rfind(". ", 0, match.start()), text.rfind("\n", 0, match.start()))
            sentence_start = boundary + 2 if boundary >= 0 else 0
            intro = text[sentence_start:match.end()].strip()
            candidates.append((len(named_items), intro, named_items))

        if not candidates:
            return text
        _, intro, items = max(candidates, key=lambda candidate: candidate[0])
        return f"{intro}:\n" + "\n".join(f"- {item}" for item in items)

    @staticmethod
    def format_contextual_answer(question: str, entries: list[Entry]) -> str | None:
        if not FOLLOWUP_QUESTION.match(question):
            return None
        terms = set(tokenize(question, expand=True))
        heading = re.compile(r"^\s*[a-z][.)]\s+(.+?)\s*:?\s*$", re.I)
        sections = []
        for entry in entries:
            lines = entry.text.splitlines()
            start = next(
                (i for i, line in enumerate(lines)
                 if (match := heading.match(line)) and terms & set(tokenize(match.group(1), expand=True))),
                None,
            )
            if start is None:
                continue
            end = next(
                (i for i in range(start + 1, len(lines)) if heading.match(lines[i])),
                len(lines),
            )
            sections.append("\n".join(lines[:start] + lines[start:end]).strip())
        return "\n\n".join(sections) if sections else None

    def locate(self, entry: Entry) -> int | None:
        """Look the entry up in the selected source itself. Returns its line, or None."""
        n = entry.text.count("\n") + 1
        span = "\n".join(self.lines[entry.line - 1: entry.line - 1 + n])
        record = {"source": entry.source, "text": entry.text}
        return entry.line if span == build_kb.exact_lines(record) else None

    def format(self, entry: Entry) -> str:
        line = self.locate(entry)
        where = (f"{self.source_path.name}, line {line} (exact copy confirmed)"
                 if line else f"NOT FOUND in {self.source_path.name}")
        return (
            f"{entry.text}\n\n"
            f"  Topic    : {entry.topic}\n"
            f"  Source   : {entry.source}  ({entry.document})\n"
            f"  Entry    : {entry.id} - {where}"
        )
