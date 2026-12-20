"""Read how wind and waves change through a Bulletin, one Step at a time.

Wind Bulletins state an Opening wind, then timed changes:
"Wind southeast 15 knots increasing to south 20 late overnight and to
southwest 25 near noon." Each wind value becomes a Step, with the time phrase
that follows it as Environment Canada words it. The first Step has no time
phrase: it is the Opening wind.

A value after "except" applies to part of the region rather than a later time,
as in "except north 15 near the east end", so its Step is marked as an
exception. Ranges such as "15 to 20" keep their upper bound, as Opening wind
does.

Wave Bulletins work the same way: "Waves 2 to 3 metres subsiding to 1 to 1.5
early this morning" gives a 3 m Step, then a 1.5 m Step early this morning.
"""

import re
from dataclasses import dataclass

from weather_tracker.interpretation.bulletins import WindState

_COMPASS = r"north(?:east|west)?|south(?:east|west)?|east|west"
_NUMBER = r"\d+(?:\.\d+)?"
_WIND_VALUE_RE = re.compile(
    rf"\b(?:(?P<direction>{_COMPASS})(?:erly)?\s+(?P<speed>{_NUMBER})"
    rf"(?:\s+to\s+(?P<high>{_NUMBER}))?"
    rf"|variable\s+(?P<variable>{_NUMBER})(?:\s+to\s+(?P<variable_high>{_NUMBER}))?"
    r"|(?P<light>light))(?:\s+knots)?\b",
    re.IGNORECASE,
)
# Where a time phrase ends: the next change, joining word, or the sentence's end
_WHEN_END_RE = re.compile(
    r"\s+(?:and|then|except|increasing|diminishing|veering|backing|becoming|rising)\b"
    r"|[.,]|$",
    re.IGNORECASE,
)
_SENTENCE_RE = re.compile(r"(?<=\.)\s+")
_WAVE_VALUE_RE = re.compile(
    rf"\b(?P<low>{_NUMBER})(?:\s+to\s+(?P<high>{_NUMBER}))?(?:\s+metres?)?"
    r"(?P<or_less>\s+or\s+less)?\b",
    re.IGNORECASE,
)
_WAVE_WHEN_END_RE = re.compile(
    r"\s+(?:and|then|except|building|subsiding)\b|[.,]|$", re.IGNORECASE
)


@dataclass(frozen=True)
class WindStep:
    when: str
    state: WindState
    direction: str | None = None
    speed_knots: float | None = None
    exception: bool = False


def read_wind_steps(text: str) -> tuple[WindStep, ...]:
    """The Steps in a Bulletin's wind sentences, in the order they're stated."""
    wind = " ".join(
        s for s in _SENTENCE_RE.split(" ".join(text.split())) if _is_wind_sentence(s)
    )
    steps = []
    previous_end = 0
    for value in _WIND_VALUE_RE.finditer(wind):
        when_end = _WHEN_END_RE.search(wind, value.end())
        steps.append(
            WindStep(
                when=wind[value.end() : when_end.start()].strip() if steps else "",
                exception="except" in wind[previous_end : value.start()].lower(),
                **_wind_value(value),
            )
        )
        previous_end = value.end()
    return tuple(steps)


@dataclass(frozen=True)
class WaveStep:
    when: str
    height_m: float
    or_less: bool = False
    exception: bool = False


def read_wave_steps(text: str) -> tuple[WaveStep, ...]:
    """The Steps in a Bulletin's wave sentences, in the order they're stated."""
    waves = " ".join(
        s for s in _SENTENCE_RE.split(" ".join(text.split())) if "waves" in s.lower()
    )
    steps = []
    previous_end = 0
    for value in _WAVE_VALUE_RE.finditer(waves):
        when_end = _WAVE_WHEN_END_RE.search(waves, value.end())
        steps.append(
            WaveStep(
                when=waves[value.end() : when_end.start()].strip() if steps else "",
                height_m=float(value.group("high") or value.group("low")),
                or_less=bool(value.group("or_less")),
                exception="except" in waves[previous_end : value.start()].lower(),
            )
        )
        previous_end = value.end()
    return tuple(steps)


def peak_wind(steps: tuple[WindStep, ...]) -> WindStep | None:
    """The strongest Step, including exceptions; the earliest one on a tie."""
    with_speed = [s for s in steps if s.speed_knots is not None]
    return max(with_speed, key=lambda s: s.speed_knots, default=None)


def _is_wind_sentence(sentence: str) -> bool:
    return sentence.lower().startswith("wind ")


def _wind_value(value: re.Match) -> dict:
    if value.group("light"):
        return {"state": WindState.LIGHT}
    if value.group("variable"):
        return {
            "state": WindState.VARIABLE,
            "speed_knots": float(
                value.group("variable_high") or value.group("variable")
            ),
        }
    return {
        "state": WindState.REPORTED,
        "direction": value.group("direction").lower(),
        "speed_knots": float(value.group("high") or value.group("speed")),
    }
