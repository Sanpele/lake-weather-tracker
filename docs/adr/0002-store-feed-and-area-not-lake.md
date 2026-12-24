# Store each Bulletin's Feed and Area as Environment Canada names them, with no Lake yet

Status: accepted, 2026-12-23

To save more lakes (#66), each Bulletin now stores its Feed code and its Area name copied straight from the title, instead of an enum of known regions. We don't store a Lake. Environment Canada's Feeds don't map one to one onto lakes: Georgian Bay is its own Feed but part of Lake Huron, and Lake Winnipeg is split across several Feeds. Grouping Areas into Lakes is a display decision for the multi-lake screens, and it can be made then without migrating stored Bulletins.

## Consequences

- An Area we haven't seen before is saved without a code change. A title whose Area can't be read is saved with a blank Area and can be fixed later with `reinterpret_bulletins`.
- A Bulletin is Whole-lake when its Area name matches its Feed's name.
- "Current", "Current at a moment" and "Last checked" are worked out per Feed, because each Feed updates on its own schedule.
- Until the screens change, the API maps Superior's Areas to its old region ids.
