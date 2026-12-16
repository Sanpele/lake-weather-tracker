"""Read the weather and hazards a forecast Bulletin mentions.

Each sentence that isn't about wind or visibility becomes a hazard line: the
sentence as Environment Canada words it, such as "Scattered showers this
evening with a risk of thunderstorms.", and the kinds of hazard it mentions.
A sentence with no known kind is left out and logged; the full forecast text
still shows it.
"""

import logging
import re
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Longer names first, so "freezing rain" isn't also read as rain
_KINDS = [
    ("thunderstorms", r"thunderstorms?"),
    ("freezing_spray", r"freezing\s+spray"),
    ("freezing_rain", r"freezing\s+rain"),
    ("freezing_drizzle", r"freezing\s+drizzle"),
    ("showers", r"showers?"),
    ("rain", r"rain"),
    ("drizzle", r"drizzle"),
    ("fog", r"fog"),
    ("snow", r"snow"),
    ("flurries", r"flurr(?:y|ies)"),
    ("smoke", r"smoke"),
    ("waterspouts", r"waterspouts?"),
]
_KIND_RE = re.compile(
    "|".join(rf"(?P<{kind}>\b{pattern}\b)" for kind, pattern in _KINDS), re.IGNORECASE
)
_SENTENCE_RE = re.compile(r"(?<=\.)\s+")
_NOT_HAZARDS = ("wind ", "visibility ")


@dataclass(frozen=True)
class HazardLine:
    text: str
    kinds: tuple[str, ...]


def read_hazards(text: str) -> tuple[HazardLine, ...]:
    """The forecast's hazard lines, in the order it states them."""
    lines = []
    for sentence in _SENTENCE_RE.split(" ".join(text.split())):
        if not sentence or sentence.lower().startswith(_NOT_HAZARDS):
            continue
        kinds = tuple(dict.fromkeys(m.lastgroup for m in _KIND_RE.finditer(sentence)))
        if kinds:
            lines.append(HazardLine(sentence, kinds))
        else:
            logger.warning(
                "Could not read a hazard from forecast sentence: %s", sentence
            )
    return tuple(lines)
