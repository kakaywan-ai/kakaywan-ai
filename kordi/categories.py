"""Sort each dictionary entry into a labelled section, like the cards of a handbook.

    Topic
      Description
      Rules and Prohibited Acts
      Penalties and Fees
      Duties and Responsible Offices
      Programs and Projects
      Hazards and Risks
      Data and Tables
      Overview

The label is chosen from words in the entry itself. Nothing is rewritten: the entry
text stays exactly as it is in the source file, it is only filed under a heading.
"""
from __future__ import annotations

import re

DESCRIPTION = "Description"
RULES = "Rules and Prohibited Acts"
PENALTIES = "Penalties and Fees"
DUTIES = "Duties and Responsible Offices"
PROGRAMS = "Programs and Projects"
HAZARDS = "Hazards and Risks"
DATA = "Data and Tables"
OVERVIEW = "Overview"
TRIGGERS = "Trigger Words"

ORDER = [TRIGGERS, DESCRIPTION, RULES, PENALTIES, DUTIES, PROGRAMS, HAZARDS, DATA, OVERVIEW]

_DEFINES = re.compile(r"\b(means?|refers? to|shall refer to|is defined as|are defined as|is an? |are the )\b")
_ACRONYM = re.compile(r"^[A-Z0-9&/.\-]{2,12} - ")
_SPECIES = re.compile(r"^\d+\. Tree Species:")
_PENALTY = re.compile(r"\b(penalt\w*|fined?|imprison\w*|fees?|pesos|surcharge\w*|sanctions?|charges?)\b|\bP\d[\d,]*\.\d\d")
_RULE = re.compile(r"\b(prohibit\w*|unlawful|shall not|no person|may not|not allowed|permits?|clearance|licen[sc]e\w*|requisites?|requirements?|violat\w*|must)\b")
_DUTY = re.compile(r"\b(duties|functions?|responsib\w*|task force|committee|authority|mandate|designat\w*|chairperson|chaired|members)\b|office shall")
_PROGRAM = re.compile(r"\b(programs?|projects?|activit\w*|strateg\w*|objectives?|action plan|implementation|output)\b")
_HAZARD = re.compile(r"\b(hazards?|flood\w*|landslides?|earthquakes?|risks?|exposure|vulnerab\w*|typhoons?|drought)\b")


def categorize(text: str, source: str = "") -> str:
    flat = " ".join(text.split())
    low = flat.lower()
    where = source.lower()
    if "table" in where or "figure" in where:
        return DATA
    if _ACRONYM.match(flat) or _SPECIES.match(flat):
        return DESCRIPTION
    if _DEFINES.search(" ".join(low.split()[:30])):
        return DESCRIPTION
    if _PENALTY.search(low):
        return PENALTIES
    if _RULE.search(low):
        return RULES
    if _DUTY.search(low):
        return DUTIES
    if _PROGRAM.search(low):
        return PROGRAMS
    if _HAZARD.search(low):
        return HAZARDS
    return OVERVIEW
