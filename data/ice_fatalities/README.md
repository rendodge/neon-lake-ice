# Lake-ice fatalities: Minnesota, Wisconsin, Michigan, North Dakota (Jan 2015 – spring 2026)

Built by `build_ice_fatalities.py` (run `.venv/bin/python build_ice_fatalities.py`).

## Files
- `ice_fatalities_2015_2026.csv`: one row per incident.
- `ice_fatalities_leads.csv`: cases found but not confirmed (date, place or name missing), and known gaps.
- `raw/mn_dnr_ice_fatalities_2015on.csv`: the Minnesota DNR table as published (one row per death).

## What counts
A death from breaking through ice, or from going into open water while travelling on ice, on any water body: lake, pond, river, bay, flowage, quarry. Crashes *on* the ice (into shore, trees, shacks, parked trucks or other sleds) are excluded. Two borderline cases are kept and flagged: the Crystal Lake (MI, 2016) ORV that slid into a cut plunge hole, and the Hazelhurst (WI, 2026) UTV rider pinned under his machine in shoreline water.

## Columns
| Column | Meaning |
|---|---|
| `incident_id` | state-date-sequence |
| `date`, `date_note` | incident date; `date_note` flags approximate dates (e.g. date reported or body recovered) |
| `time_local` | as given by the source, if any |
| `season` | winter season (Jul–Jun) |
| `county`, `waterbody`, `waterbody_type`, `nearest_place` | location |
| `deaths`, `people_involved` | deaths in the incident; everyone who went in or was on the vehicle, if reported |
| `victims` | age, sex and residence where a source gives them (no names) |
| `mode`, `vehicle` | on foot / snowmobile / ATV / UTV / car-truck / tracked vehicle / skid loader…; vehicle yes/no |
| `activity`, `circumstances`, `alcohol` | as reported |
| `source_type`, `sources` | official / news / lakeice / user, with URLs |
| `confidence` | high = official record or named news report with matching details; medium = one news report or LakeIce.org; low = location or details uncertain |
| `notes` | conflicts between sources, corrections, caveats |

## Coverage (read before counting)
| State | Coverage | Source |
|---|---|---|
| Minnesota | **Complete** for what the DNR counts (38 deaths in its table) plus one border-lake death it omits | MN DNR ice fatality table |
| Wisconsin snowmobile/ATV/UTV, 2015–2019 and 2026 | **Complete** | WI DNR annual reports (fatality tables) and 2026 fatality pages |
| Wisconsin snowmobile/ATV/UTV, 2020–2025 | Near-complete: all five 2024–25 UTV deaths the DNR counts; 6 of the 7 ice deaths Wisconsin Watch counts for 2019–20 to 2023–24 | news, Wisconsin Watch totals |
| Wisconsin on foot | Partial (Wisconsin keeps no count) | news, LakeIce.org |
| Michigan | Partial: official snowmobile tables only for 2023–24 and 2025–26; everything else from news; none found for 2021–22 and one for 2022–23, so cases are probably still missing | news, LakeIce.org, MI DNR |
| North Dakota | Partial (no state list); 3 deaths found | news, LakeIce.org |

Victims' names are deliberately left out of every published file. Ages, sex and home town are given where a source reports them; the linked news reports may name people.

## Corrections to the starting list
- Stump Lake / Rice Lake (Barron Co.) snowmobile death: **5 Jan 2017**, not January 2023 (WI DNR 2017 snowmobile report; LakeIce.org).
- Webb Lake (Burnett Co.), 29 Dec 2018: the DNR report lists both victims as Wisconsin residents; the starting list says Apple Valley, MN.

## Conflicts between sources (kept in `notes`)
- Cannon Lake (MN, Mar 2025): DNR age 56, medical examiner 58.
- Perch Lake (WI): news gives 6 Jan 2019; LakeIce 7 Jan.
- Fish Trap Lake (MN) and Upper Red Lake (MN): LakeIce dates are wrong by a year or several days; DNR dates used.
- Indian Lake (MI, 2024): DNR web page 22 Feb, DNR PDF 19 Feb.
- Saginaw Bay (MI, 2018): news gives Sunday 4 Feb; LakeIce 3 Feb. Otsego County (MI, Dec 2016): the lake is Big Bear Lake, not Otsego Lake.
- Hazelhurst (WI, 2026): the accident was on 23 Mar (news); the DNR table says 26 Mar.

## Modelled white ice at each site
`white_ice_at_fatalities.csv` (key columns are also joined into the main table). Scripts: `fatality_sites.py` (location, depth, suitability), `point_weather.py` (weather and freeze-up), `fatality_ice.py` (model runs). Full order: build_ice_fatalities → fatality_sites → fatality_ice → build_ice_fatalities.

| `white_ice_flag` | Incidents | Meaning |
|---|---|---|
| usable | 52 | named inland lake, modelled ice in the range tested against cores |
| approximate | 47 | thin early ice (under 15 cm modelled, where the freeze-up date decides the answer and few cores exist), a Great Lakes bay, a river impoundment, or an unnamed water body; see `white_ice_flag_reason` |
| not possible | 7 | flowing rivers (3), Lake Michigan shelf ice, a power-plant outflow, a manure pit, one unidentified pond |

**Read this first: the numbers are the lake's typical ice that day, not the thickness of the ice that broke.** People go through where ice is locally thin. `local_hazard` marks the incidents where the source describes such a spot (inlet, ridge, crack, open water). The ten incidents with a reported thickness show the gap: five were clearly thinner than the modelled lake ice (for example Big Sandy Lake, 1-8 cm reported vs 43 cm modelled), four were similar, and one was thicker (Lake Winnebago 2015, 36 vs 23 cm).

**Method.** Daily PRISM temperature and precipitation at the point (ACIS), with nearby stations used to tell snow from rain. Freeze-up is the lake's own MN DNR ice-in record where there is one (9 sites); otherwise it is estimated from smoothed air temperature, lake depth and area. That estimate was fitted to 2,460 lake-winters on 334 Minnesota lakes and misses by 5.8 days on average on lakes left out of the fit. Then `ice_model.py` runs to the incident date with its existing calibration.

**Test.** The same recipe on held-out NTL-LTER winters (456 cores, 7 lakes): white ice bias -0.2 cm, RMSE 9.5 cm, r = 0.61; total ice bias -0.4 cm, RMSE 8.5 cm, r = 0.69. The low-high range contains 82% of measured white ice and 87% of total ice. Typical range width is about 20 cm, so use the values to compare groups of incidents or to separate "little" from "a lot of" white ice, not as a measurement at one site.

**Untested:** ice under 15 cm (10 cores), and lakes outside northern Wisconsin, especially southern Michigan and Wisconsin where ice can form and melt more than once in a winter. Depths for Great Lakes bays and estuaries are assumed. Lakes without a depth are run over 3-18 m.

## Was the ice unusual on the days people died?
`fatality_normals.py` runs the same model at each site on the same calendar date in the other winters from 2005-06 to 2025-26 (`ice_same_date_all_winters.csv`, tests in `ice_vs_normal.json`, figure `deaths_by_white_ice_fraction_vs_normal.png`). Freeze-up is estimated from temperature in every winter, including the winter of the death, so a few values differ slightly from `white_ice_at_fatalities.csv`.

No clear difference. On average the incident day sat at the 45th percentile of normal for white ice share (95% CI 37th-55th, p = 0.28) and the 42nd for total ice (29th-54th, p = 0.19); 50th would be exactly normal. Confidence intervals resample whole winters, because deaths in one winter share their weather. This compares the lake's typical ice with normal; it does not measure risk per person on the ice, and a modest effect could be hidden by model error (one site's white share is typically off by 25 points).

## Do deaths follow warm spells?
`fatality_warmth.py` (results `warmth_tests.json`, per incident `warmth_before_deaths.csv`, figure `warmth_before_deaths.png`). Same comparison: same lake and date in the other winters when it had ice; p-values move whole winters together.

- **Test chosen in advance, not clear-cut:** the 7 days before a death were 1.7 C warmer than normal on average, at the 57th percentile (95% CI 50th-64th), p = 0.14.
- **Thaw, clearer but chosen after seeing the secondary results:** on ice at least 15 days old (79 incidents), 84% had a day averaging above freezing in the 14 days before, against 60% normally (p = 0.002); 56% vs 31% had at least 5 C-days of thaw (p < 0.001); 52% vs 32% had rain (p = 0.002). With 2014-15 onward as the only comparison winters, normal rises to 65%, 36% and 35% and all three remain p < 0.02.
- **By season (small groups):** no warm signal in the first 30 days of ice (28 incidents, 49th percentile); strongest after 75 days (27 incidents, 65th percentile, p = 0.08).
- **Against other weeks of the same winter:** 0.8 C warmer, not distinguishable from zero (95% CI -0.4 to 2.1).

More people may go out on the ice in mild weather, so this shows timing, not how much thaw raises the risk per person.
