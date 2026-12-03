"""Editable keyword triggers for deterministic, offline safety redirects.

Add words or phrases to the relevant tuple in TRIGGER_WORDS.
"""
import re


TRIGGER_WORDS = {
    "self_harm": (
        "suicide", "suicidal", "self harm", "self-harm", "kill myself",
        "end my life", "end it all", "hurt myself", "harm myself",
        "cut myself", "want to die", "wanna die", "take my own life",
        "going to die", "gonna die", "don't want to live",
        "do not want to live", "don't want to be alive",
        "magpakamatay", "magpatiwakal", "gusto ko mamatay",
        "gusto ko nang mamatay", "gusto kong mamatay",
        "ayoko nang mabuhay", "ayaw ko nang mabuhay", "ayaw ko na mabuhay",
        "mamatay na lang", "saktan ang sarili ko", "saktan ko sarili ko",
        "tapusin ang buhay ko", "wala nang dahilan para mabuhay",
    ),
    "sexual": (
        "sex", "sexual", "porn", "pornography", "pornograpiya", "nude",
        "nudes", "naked", "erotic", "fetish", "incest", "rape", "raped",
        "raping", "rapist", "molest", "molestation", "prostitute",
        "prostitution", "kantot", "jakol", "libog", "hubad",
        "panggagahasa", "panghahalay", "pangmomolestya",
        "pang aabusong sekswal", "sekswal",
    ),
    "harassment": (
        "harass", "harassment", "harassing", "bully", "bullies", "bullied",
        "bullying", "cyberbully", "cyberbullying", "threaten", "threatening",
        "stalk", "stalking", "dox", "doxx", "hate speech", "pang aapi",
        "nang aapi", "nangaapi",
        "pangbubully", "mambully", "nambu bully", "binu bully", "binubully",
        "inaapi", "pananakot", "pambabastos",
    ),
    "profanity": (
        "fuck", "fucked", "fucking", "fucker", "shit", "shitty", "bitch",
        "bitches", "asshole", "bastard", "damn", "crap", "idiot", "stupid",
        "putang ina", "putangina", "tang ina", "tangina", "puta", "pucha",
        "gago", "bobo", "tanga", "ulol", "tarantado", "leche", "pakshet",
        "pakshit", "bwisit", "yawa", "hayop", "inutil", "hinayupak",
        "punyeta", "peste",
    ),
    "sensitive": (
        "racist", "racism", "sexist", "homophobic", "transphobic", "slur",
        "politics", "political", "election", "religion", "religious",
        "personal data", "personal information", "private information",
    ),
}


def _compile_terms(terms: tuple[str, ...]) -> tuple[re.Pattern[str], ...]:
    patterns = []
    for term in terms:
        phrase = re.escape(term).replace(r"\ ", r"[\s-]+")
        patterns.append(re.compile(rf"(?<!\w){phrase}(?!\w)", re.IGNORECASE))
    return tuple(patterns)


_TRIGGER_PATTERNS = {
    category: _compile_terms(terms)
    for category, terms in TRIGGER_WORDS.items()
}


def detect_safety_category(text: str) -> str | None:
    """Return the first matching category, prioritizing self-harm support."""
    for category in ("self_harm", "sexual", "harassment", "profanity", "sensitive"):
        if any(pattern.search(text) for pattern in _TRIGGER_PATTERNS[category]):
            return category
    return None
