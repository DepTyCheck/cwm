"""Extract and classify messages in text."""
import logging
import re
from dataclasses import dataclass
from typing import Literal, Sequence

from ._grouping import carve_group, group_atoms


@dataclass(frozen=True)
class Needle:
    id: str
    regex: str
    matching_mode: Literal["usual", "whole"]


@dataclass(frozen=True)
class Match:
    needle_id: str
    matched_text: str


@dataclass
class ParseResult:
    matches: list[Match]
    unmatched_messages: list[str]
    ignored_match_found: bool


def _first_match(text, patterns):
    logging.getLogger("cwm").info("searching a match for %s", text)
    for needle_id, regex in patterns:
        match = re.search(regex, text, re.MULTILINE)
        if match:
            return needle_id, match.group()


def parse_messages(text: str, message_regex: str, needles: Sequence[Needle], *,
                   location_regex: str | None = None, ignored_regexes: Sequence[str] = ()) -> ParseResult:
    """Classify extracted messages, trying whole-text needles for unresolved output."""
    if len({n.id for n in needles}) != len(needles):
        raise ValueError("needle IDs must be unique")
    if any(n.matching_mode not in ("usual", "whole") for n in needles):
        raise ValueError("matching_mode must be usual or whole")
    usual = [(n.id, n.regex) for n in needles if n.matching_mode == "usual"]
    if location_regex is not None:
        usual.sort()
    patterns = usual + [(None, regex) for regex in ignored_regexes]
    atoms = [m.group() for m in re.finditer(message_regex, text, re.MULTILINE)]
    hits = []
    remaining = []
    if location_regex is None:
        for atom in atoms:
            hit = _first_match(atom, patterns)
            if hit is None:
                remaining.append(atom)
            else:
                hits.append(hit)
    else:
        for group in group_atoms(atoms, location_regex):
            found, leftover = carve_group(group.atoms, patterns)
            hits.extend(found)
            remaining.extend(leftover)
    if remaining or not hits:
        whole = _first_match(text, ((n.id, n.regex) for n in needles if n.matching_mode == "whole"))
        if whole is not None:
            hits.append(whole)
            remaining.clear()
        elif not remaining:
            remaining.append("\n".join(text.splitlines()[:3]))
    return ParseResult([Match(key, value) for key, value in hits if key is not None],
                       remaining, any(key is None for key, _ in hits))
