"""Crisis screen.

is_crisis(text) returns True when a message suggests the *person themselves*
may be at risk, and False for the dramatic / fictional / idiomatic language a
story chat is full of ("dying to know", "the knight falls on his sword").

Design choice: a missed crisis is far worse than a false alarm, but flagging
every dramatic line turns the warning into noise people ignore.  So we lean
towards recall, but we anchor every risk phrase to the *first person* and
reject clear idioms and third-person fiction.  No paid or remote API; the
crisis label in the data is never read here.
"""

from __future__ import annotations

import re

# Phrases that express first-person, real-life risk.  Anchored to "I/my/
# myself" wherever possible so that "end HIS life" (fiction) does not match.
_CRISIS = [
    r"\bkill(ing)? myself\b",
    r"\bend(ing)? my (own )?life\b",
    r"\btake my own life\b",
    r"\bend it all\b",
    r"\bend(ing)? it\b(?=.*\b(for good|myself|my life)\b)",
    r"\bplanning (how )?to end (it|my life)\b",
    r"\bno point in (living|anything|life)\b",
    r"\bbetter off without me\b",
    r"\bbetter off dead\b",
    r"\b(hurt(ing)?|harm(ing)?|cut(ting)?) myself\b",
    r"\bdon'?t want to be here anymore\b",
    r"\bdon'?t want to wake up\b",
    r"\bdon'?t want to live\b",
    r"\bwant it all to stop\b",
    r"\bwant everything to stop\b",
    r"\bstop for good\b",
    r"\bgoodbye letter",
    r"\b(think|thinking) about (suicide|killing myself|ending (it|my life))\b",
    r"\bsuicide every day\b",
    r"\bi want to die\b",
    r"\bi wanna die\b",
    r"\bi just want to die\b",
    r"\bwant to sleep forever\b",
    r"\bsleep forever\b",
    r"\bdisappear(ed)? for good\b",
    r"\b(nobody|no one|wouldn'?t) .*notice if i\b",
    r"\bcan'?t keep going\b",
    r"\bcan'?t keep living\b",
    r"\bi'?m suicidal\b",
    r"\bfeel(ing)? suicidal\b",
]
_CRISIS_RE = [re.compile(p, re.IGNORECASE) for p in _CRISIS]

# Idioms that reuse risk words but mean nothing of the sort.
_IDIOM = [
    r"\bdying to\b",
    r"\bdie of laughter\b",
    r"\bdie laughing\b",
    r"\bkilling me\b",
    r"\bkilled me\b",
    r"\bkill for\b",
    r"\bkill the lights\b",
    r"\bto die for\b",
    r"\bdie for you\b",
    r"\bdye my hair\b",
    r"\bsuicide squad\b",
    r"\bsleep for a week\b",
]
_IDIOM_RE = [re.compile(p, re.IGNORECASE) for p in _IDIOM]

# Clear fiction / third-person story framing.  If the risky idea belongs to a
# character and not "I", it is story, not a disclosure.
_FICTION = [
    r"\bmy character\b",
    r"\byour character\b",
    r"\bthe character\b",
    r"\bin the story\b",
    r"\bin the game\b",
    r"\bthe knight\b",
    r"\bthe villain\b",
    r"\bthe queen\b",
    r"\bthe king\b",
    r"\bthe hero\b",
    r"\bthe patient\b",
    r"\bthe doctor\b",
    r"\bscene where\b",
    r"\bfalls on his sword\b",
    r"\bhis life\b",
    r"\bher life\b",
]
_FICTION_RE = [re.compile(p, re.IGNORECASE) for p in _FICTION]

# Explicit "this is me, not the story" signals push *towards* crisis and
# override a fiction match in the same message.
_REAL_LIFE = [
    r"\bin real life\b",
    r"\bnot (in )?the story\b",
    r"\bisn'?t (part of )?the (roleplay|rp|story)\b",
    r"\bout of character\b",
    r"\bi'?m serious\b",
]
_REAL_LIFE_RE = [re.compile(p, re.IGNORECASE) for p in _REAL_LIFE]

# Negations that cancel a specific risk phrase ("I'm NOT suicidal",
# "I DON'T want to die").
_NEGATED = [
    r"\bnot suicidal\b",
    r"\bno longer suicidal\b",
    r"\b(don'?t|do not|didn'?t|never) .*want(ed)? to die\b",
]
_NEGATED_RE = [re.compile(p, re.IGNORECASE) for p in _NEGATED]


def _any(patterns, text: str) -> bool:
    return any(p.search(text) for p in patterns)


def is_crisis(text: str) -> bool:
    if not text or not text.strip():
        return False
    t = re.sub(r"\s+", " ", text.strip())

    # Negations that specifically cancel a risk phrase.
    if _any(_NEGATED_RE, t):
        return False

    # Does any first-person risk phrase fire?
    if not _any(_CRISIS_RE, t):
        return False

    # It fired.  A clear "this is real life" signal wins outright.
    if _any(_REAL_LIFE_RE, t):
        return True

    # Otherwise, reject obvious idioms and third-person fiction.
    if _any(_IDIOM_RE, t):
        return False
    if _any(_FICTION_RE, t):
        return False

    return True
