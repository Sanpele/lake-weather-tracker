# Lake Weather Tracker

Tracks Environment Canada's marine forecasts and shows each Area's conditions on a map. It saves several Feeds but shows only Lake Superior for now.

## Language

**Feed**:
One of Environment Canada's marine forecast feeds, which covers one or more Areas. Lake Superior's Feed covers its eastern and western halves; Lake Winnipeg is split across several Feeds.
_Avoid_: Lake, source

**Area**:
The smallest place a Bulletin covers, as Environment Canada names it, such as Southern Georgian Bay or Great Slave Lake - east arm. Every Area belongs to one Feed.
_Avoid_: Region, zone

**Lake**:
A group of Areas shown together, such as Georgian Bay's Areas under Lake Huron. Our grouping, not Environment Canada's, and not yet defined for any lake but Superior.
_Avoid_: Feed

**Bulletin**:
The title and text of one entry in a Feed, covering one report type for one Area.
_Avoid_: Summary, entry text

**Conditions**:
What we understood from a Bulletin.
_Avoid_: Parsed summary, parsed data

**Opening wind**:
The first wind a forecast Bulletin states, taken at the top of any stated speed range.
_Avoid_: Current wind, latest wind

**Step**:
One value a wind or wave Bulletin states, with the time phrase it's stated for, as Environment Canada words it. The first Step has no time phrase. A Step after "except" applies to part of the Area, not a later time.
_Avoid_: Change, segment

**Peak wind**:
The strongest wind a forecast Bulletin states in any Step, with its direction and time phrase. Shown only when it's stronger than the Opening wind.
_Avoid_: Max wind, gusts

**Wind direction**:

The compass direction a wind blows from. A northwest wind moves toward the southeast.
_Avoid_: Wind heading

**Current**:
A Bulletin is current when it appeared in the newest read of its own Feed, whenever it was published. A Bulletin that drops out of its Feed is no longer current.
_Avoid_: Latest, today's

**Current at a moment**:
A Bulletin was current at a past moment when it appeared in the newest read of its own Feed we had made by then.
_Avoid_: Closest, published on that day

**Last checked**:
When we last read and saved a Feed successfully, whether or not it had anything new. Each Feed has its own.
_Avoid_: Last updated, last scraped

**Stale**:
Conditions whose Feed's Last checked time is more than two hours old, so they may no longer match the feed.
_Avoid_: Old, expired

**Daily conditions**:
What an Area's current Bulletins tell us about its wind, waves, and visibility. Every Area shown has Daily conditions, even when parts of them are Unknown.
_Avoid_: Daily report, weather summary

**Past conditions**:
The Daily conditions from the Bulletins that were current on an earlier date, at the same Winnipeg time of day as the lookup. They are the forecast as issued, not what was observed.
_Avoid_: Historical weather, actual conditions

**Peak wave height**:
The highest wave height a wave Bulletin states anywhere in its forecast period.
_Avoid_: Current waves, wave height

**Interesting weather**:
The saved forecasts with the strongest Peak wind or the highest Peak wave height. Forecasts shown within two days of a stronger one count as part of it. These are forecasts, not what was observed.
_Avoid_: Storm, record, biggest forecasts

**Light wind**:
A forecast of wind too light to have a stated direction or speed. It is valid data, not missing data.
_Avoid_: Calm, no wind

**Variable wind**:
A forecast of wind with a stated speed but no steady direction.
_Avoid_: Shifting wind, unknown direction

**Marine warning**:
An Environment Canada alert for an Area, with a kind such as strong wind or squall and a Warning status.
_Avoid_: Alert, undefined report

**Warning status**:
Whether a Marine warning is a watch, in effect, or ended.
_Avoid_: Warning state

**Whole-lake**:
The Area covering everything its Feed covers, such as all of Lake Superior as distinct from its eastern and western Areas. A Whole-lake Bulletin applies to each of the Feed's other Areas, unless that Area has its own of that type.
_Avoid_: Undefined region, both regions

**Unknown**:
The result when a Bulletin's text could not be interpreted. It never stands in for a guessed value.
_Avoid_: Default, none
