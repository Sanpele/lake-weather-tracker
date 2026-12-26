# US National Weather Service forecasts (issue #142)

Research for [#142](https://github.com/Sanpele/lake-weather-tracker/issues/142). All sources checked **2026-12-26**. "Measured" means I called the service and looked. Anything marked **unverified** I could not confirm from a primary source.

The question: is the National Weather Service (NWS) marine data good enough to show conditions for the US side of the Great Lakes, starting with Lake Superior?

## Bottom line

- **Yes, use it, in its gridded form.** `api.weather.gov` gives wind speed, direction, gusts and wave height as numbers, about a week ahead, for every US point I tried on all five lakes. It's free and needs no key.
- **Don't parse the text forecasts.** They hold the same forecast in different wording from Environment Canada's, so we'd need a second set of readers for no extra data.
- **Two US Areas are enough for Superior.** The six offshore zones divide into a west and an east group, almost exactly where our map already splits.
- **It matters most in the worst weather.** For the 2026-03-16 storm, NWS forecast winds to 60 kt and waves of 22 to 27 ft (about 7 to 8 m) on the US side. Our map showed Environment Canada's 50 kt over the eastern half and 40 kt over the western half, and the panel's highest waves were 5 m.
- **Start saving early.** The API has no past grids, so our history begins when we start.
- **It can't cover the Canadian side.** That question is #143.

## Text or grid

| | Gridded forecast | Text forecast (`GLF`, `NSH`) |
|---|---|---|
| Wind | Speed, direction and gusts as numbers | "West gales to 40 knots diminishing to 30 knots" |
| Waves | Height in metres | Ranges in feet, with an "occasionally to" height |
| Time | A start time and length for each value | Named periods: Tonight, Sunday, Sunday night |
| Reach (measured) | Wind about 7 days, waves about 6 | 5 days |
| New work | Unit conversion, and choosing points | New readers for wording, periods and zones |
| Fit with our Bulletins | Poor: there is no title or text | Better, but still a different format |

The two should agree: NWS tells forecasters to keep the text consistent with the grid ([NWSI 10-312](https://www.weather.gov/media/directives/010_pdfs/pd01003012curr.pdf), section 2.2).

Our own readers can't be reused. On a week of Superior's open lake text, the wind reader understood none of 1,572 forecast periods. The wave reader accepted them all, but took **feet as metres**, so "3 to 5 feet" became 5 m (measured).

Units in the grid are km/h, degrees and metres (measured). The wind converts to whole knots: 48.152 km/h is 26 kt.

## Getting the data

- **Find a grid cell:** `/points/{lat},{lon}` names it, then `/gridpoints/{office}/{x},{y}` has the numbers. Marine points only have this raw grid, not the simpler forecast endpoints ([API documentation](https://www.weather.gov/documentation/services-web-api)). Cells are about 2.5 km across.
- **Cells can change:** the documentation warns that a point's cell, or even its office, occasionally changes, so look them up again now and then.
- **Cost and limits:** free, "open data, free to use for any purpose". The rate limit isn't published. Going over it returns an error that usually clears within 5 seconds (same page). Reading a few points every 30 minutes should be far below it.
- **Identify ourselves:** a `User-Agent` header is required (same page).
- **Credit:** NWS information is public domain, but we mustn't claim it as ours, imply that NWS endorses us, or change it and present it as official ([disclaimer](https://www.weather.gov/disclaimer)). A label such as "Based on National Weather Service data" would suit.

### How often it changes

- The text comes out four times a day: 03, 09, 15 and 21 UTC for the open lake, and an hour later for nearshore (NWSI 10-312, sections 2.2.3 and 4.2.3). A week of Superior's open lake forecasts matched this (measured).
- Grids change when a forecaster updates them, and each says when in `updateTime`. The five offices I sampled had all updated within the last two and a half hours (measured). I found no published schedule: **unverified**.
- Environment Canada's Great Lakes forecasts come out at 03:00, 10:30 and 18:30 Eastern ([Radio Aids to Marine Navigation 2026](https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/environment-climate-change-marine-ice-warning-forecast-programs.html), read through a search summary).

## Zones and Areas

NWS lists 31 zones for Superior. Most are nearshore strips within 5 nautical miles of land, and one is a river. Six cover the open lake to the border (measured from their outlines):

| Zone | Longitude | Group |
|---|---|---|
| LSZ162 | -91.95 to -89.64 | West |
| LSZ263 | -90.44 to -88.52 | West |
| LSZ264 | -88.66 to -87.57 | West |
| LSZ265 | -88.19 to -87.29 | West |
| LSZ266 | -87.59 to -85.98 | East |
| LSZ267 | -85.98 to -84.83 | East |

Map v2 splits the lake at about -87.15, so these groups fit the arrows we already draw.

**One point per lake isn't enough.** At 18:00 UTC on 2026-12-26, one point in each zone gave 21 to 29 kt and 1.2 to 3.7 m. Environment Canada said 25 kt and 2 m for both its Areas. I suggest one point in each of the six zones, showing the strongest in each group. How well one point stands for its whole zone is **unverified**.

**Outlines:** the zone list has none, but each zone's own page does (`/zones/forecast/LSZ264`). There are also [shapefiles](https://www.weather.gov/gis/MarineZones), last updated 2026-04-16.

**Other lakes:** a US point on each of Huron, Erie, Ontario and Michigan returned wind and waves in the same format (measured, one point each).

## Warnings

`/alerts/active?area=LS` lists active alerts with the kind, start, end and zones, so there's no title to interpret.

| Wind | NWS | Environment Canada |
|---|---|---|
| 20 or 22 to 33 kt | Small Craft Advisory, from 22 kt | Strong wind warning, from 20 kt, May to November only |
| 34 to 47 kt | Gale Warning | Gale warning |
| 48 to 63 kt | Storm Warning | Storm warning |
| 64 kt or more | Hurricane Force Wind Warning | Hurricane force wind warning |

Two differences matter:

- **Gusts:** NWS counts frequent gusts as well as steady wind ([NWSI 10-303](https://www.weather.gov/media/directives/010_pdfs/pd01003003curr.pdf), appendix A). Environment Canada leaves gusts out ([Great Lakes products](https://www.canada.ca/en/environment-climate-change/services/general-marine-weather-information/understanding-forecasts/regional/products-services-great-lakes.html), read through a search summary). The US side can have a warning when the Canadian side doesn't, in the same wind.
- **Season:** on 2026-12-26 both sides had winds around 25 kt. The US side had Small Craft Advisories and the Canadian side had no warning, as its strong wind warnings stop in November.

The 22 kt figure is NWS's Central Region threshold, also from a search summary. Gaylord's and Marquette's own thresholds are **unverified**.

## History

- **The API keeps about a week** of text forecasts, and no past grids that I found (measured).
- **Text archive:** Iowa State University's [archive](https://mesonet.agron.iastate.edu/wx/afos/) has Superior's open lake forecast for every year I tried, back to 2001 (measured). It isn't an NWS service.
- **Grid archive:** NOAA's [`noaa-ndfd-pds`](https://noaa-ndfd-pds.s3.amazonaws.com/) storage has a Great Lakes folder. Whether it goes back far enough, and has the marine values, is **unverified**. The files would need new tools to read.

## Winter

- **Open lake forecasts run all year.** February 2026 had about four a day (measured).
- **Nearshore forecasts can stop for ice** (NWSI 10-312, section 4.2.2). Marquette and Duluth kept going in February 2026. Gaylord, which covers Whitefish Bay, issued none that month and resumed in March (measured).
- **Waves assume open water.** NWS leaves waves out of the text when ice covers about 80% or more of a zone (NWSI 10-312, page 7). What the grid shows then is **unverified**, so check it in February before trusting winter waves.

## Recommendation

1. Read the grid at six fixed points on Superior on the existing 30-minute schedule, and save the result each time its `updateTime` changes. Start this before any screen shows it, as we did for the other lakes (#68).
2. Read active alerts for the same six zones.
3. Decide in #143 how the two countries' forecasts share the map, then build the display.

**What it would change here:** `GLOSSARY.md` and ADR 0002 define a Feed, an Area and a Bulletin as Environment Canada's. Grid values have no title or text, so I'd store them in their own table instead of making up Bulletins. That's a decision for #143.

**Not looked at:** forecast accuracy, buoy readings (#70), and models that cover both sides (#143).
