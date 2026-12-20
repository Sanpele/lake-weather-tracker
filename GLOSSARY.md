# Lake Weather Tracker

Tracks Environment Canada's marine forecasts and shows each region's conditions on a map. It covers only Lake Superior for now.

## Language

**Bulletin**:
The title and text of one entry in the marine feed, covering one report type for one area of the lake.
_Avoid_: Summary, entry text

**Conditions**:
What we understood from a Bulletin.
_Avoid_: Parsed summary, parsed data

**Opening wind**:
The first wind a forecast Bulletin states, taken at the top of any stated speed range.
_Avoid_: Current wind, latest wind

**Step**:
One value a wind or wave Bulletin states, with the time phrase it's stated for, as Environment Canada words it. The first Step has no time phrase. A Step after "except" applies to part of the region, not a later time.
_Avoid_: Change, segment

**Peak wind**:
The strongest wind a forecast Bulletin states in any Step, with its direction and time phrase. Shown only when it's stronger than the Opening wind.
_Avoid_: Max wind, gusts

**Wind direction**:

The compass direction a wind blows from. A northwest wind moves toward the southeast.
_Avoid_: Wind heading

**Current**:
A Bulletin is current when it appeared in the newest feed we read, whenever it was published. A Bulletin that drops out of the feed is no longer current.
_Avoid_: Latest, today's

**Current at a moment**:
A Bulletin was current at a past moment when it appeared in the newest feed we had read by then.
_Avoid_: Closest, published on that day

**Last checked**:
When we last read and saved the marine feed successfully, whether or not it had anything new.
_Avoid_: Last updated, last scraped

**Stale**:
Conditions whose Last checked time is more than two hours old, so they may no longer match the feed.
_Avoid_: Old, expired

**Daily conditions**:
What a region's current Bulletins tell us about its wind, waves, and visibility. Every region has Daily conditions, even when parts of them are Unknown.
_Avoid_: Daily report, weather summary

**Past conditions**:
The Daily conditions from the Bulletins that were current on an earlier date, at the same Winnipeg time of day as the lookup. They are the forecast as issued, not what was observed.
_Avoid_: Historical weather, actual conditions

**Peak wave height**:
The highest wave height a wave Bulletin states anywhere in its forecast period.
_Avoid_: Current waves, wave height

**Light wind**:
A forecast of wind too light to have a stated direction or speed. It is valid data, not missing data.
_Avoid_: Calm, no wind

**Variable wind**:
A forecast of wind with a stated speed but no steady direction.
_Avoid_: Shifting wind, unknown direction

**Marine warning**:
An Environment Canada alert for an area of the lake, with a kind such as strong wind or squall and a Warning status.
_Avoid_: Alert, undefined report

**Warning status**:
Whether a Marine warning is a watch, in effect, or ended.
_Avoid_: Warning state

**Whole-lake**:
The area covering all of Lake Superior, as distinct from the eastern and western regions. A Whole-lake Bulletin applies to both regions, unless a region has its own of that type.
_Avoid_: Undefined region, both regions

**Unknown**:
The result when a Bulletin's text could not be interpreted. It never stands in for a guessed value.
_Avoid_: Default, none
