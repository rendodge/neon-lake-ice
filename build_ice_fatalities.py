#!/usr/bin/env python3
"""Lake-ice fatalities in Minnesota, Wisconsin, Michigan and North Dakota, Jan 2015 - spring 2026.

Inclusion: a death from breaking through ice, or from going into open water while travelling on ice
(on foot, by vehicle, snowmobile, ATV/UTV...), on a lake, pond, river, flowage or bay. Crashes ON the
ice (hitting the shore, trees, shacks or other machines) are excluded.

One row per incident. Sources, in order of authority:
  official   state agency per-incident record:
             - MN DNR ice fatality table (dnr.state.mn.us/safety/ice/ice-fatalities.html; the raw extract,
               2015 on, is data/ice_fatalities/raw/mn_dnr_ice_fatalities_2015on.csv)
             - WI DNR Snowmobile / ATV / Recreational Vehicle annual reports 2014-15 to 2019 (fatality
               tables), and the WI DNR 2026 snowmobile and ATV/UTV fatality summary pages
             - MI DNR Law Enforcement snowmobile fatality summaries (2023-24, 2025-26 seasons online)
  news       named local or national news report(s)
  lakeice    LakeIce.org season fatality pages (2015-2020; compiled from news by a volunteer site)
  user       supplied by the user, not yet confirmed in a source (flagged in notes)
Victims' names are deliberately left out of this file and its outputs. If the local, git-ignored file
data/ice_fatalities/private/victim_names.csv exists, a copy of the table with names is written next to it.
Coverage is complete only for Minnesota (the DNR table) and for Wisconsin snowmobile/ATV/UTV deaths
2015-2019 and 2026. Elsewhere, especially walking/ice-fishing deaths in WI, MI and ND, it is a partial
compilation from news searches: see data/ice_fatalities/README.md.

Modelled ice thickness columns are joined from white_ice_at_fatalities.csv. Full order:
build_ice_fatalities.py -> fatality_sites.py -> fatality_ice.py -> build_ice_fatalities.py

Run: .venv/bin/python build_ice_fatalities.py
Outputs: data/ice_fatalities/ice_fatalities_2015_2026.csv, data/ice_fatalities/ice_fatalities_leads.csv
"""
import csv
import os
from collections import OrderedDict

OUT = os.path.join("data", "ice_fatalities")
COLS = ["incident_id", "state", "date", "date_note", "time_local", "season", "county", "waterbody", "waterbody_type",
        "nearest_place", "deaths", "people_involved", "victims", "mode", "vehicle", "activity", "circumstances",
        "alcohol", "source_type", "sources", "confidence", "notes"]
ICE = ["white_ice_flag", "white_ice_flag_reason", "white_ice_cm", "white_lo_cm", "white_hi_cm", "total_ice_cm", "total_lo_cm", "total_hi_cm", "local_hazard"]  # from fatality_ice.py

MN_URL = "https://dnr.state.mn.us/safety/ice/ice-fatalities.html"
WI_SNOW = "https://dnr.wisconsin.gov/topic/snowmobile/CrashInfo"
WI_ATV = "https://dnr.wisconsin.gov/topic/ATV/CrashInfo"
LI = "http://lakeice.squarespace.com/{}/"


def mode_from_type(t):
    t = t.lower()
    if "snowmobile" in t:
        return "snowmobile"
    if "side-by-side" in t:
        return "UTV (side-by-side)"
    if "atv" in t:
        return "ATV"
    if "ohv" in t:
        return "OHV (type not given)"
    if "truck" in t:
        return "truck"
    if "tracked" in t:
        return "tracked vehicle"
    if "skid" in t:
        return "skid loader"
    if "vehicle" in t:
        return "car/truck"
    if "walk" in t or "dock" in t:
        return "on foot"
    return "unknown"


def wtype(name):
    n = name.lower()
    if "river" in n:
        return "river"
    if "pond" in n:
        return "pond"
    if "pit" in n:
        return "other (manure pit)"
    return "lake"


# extra detail for Minnesota DNR rows, keyed by (DNR date, waterbody) - from news / LakeIce
MN_EXTRA = {
    ("02/01/2015", "Lake Benton"): dict(victims_text="female (29) and male (54)", activity="ice fishing", people_involved="2",
                                       circumstances="left a fish house early on 1 Feb; his pickup went through near Norwegian Creek Campground; bodies recovered about one and two weeks later",
                                       sources="https://www.mprnews.org/story/2015/02/09/missing-ice-fishing; " + LI.format("feb-2015"), notes="LakeIce calls it 'Lake Brenton'"),
    ("03/03/2015", "Lake Andrew"): dict(victims_text="male (50, Alexandria) and grandson (2)", people_involved="2",
                                        circumstances="tracked, cabbed ATV with a snow plow went through an isolated weak spot on his 50th birthday; the boy died about a month later",
                                        sources="https://www.mprnews.org/story/2015/03/04/atv-accident; https://www.startribune.com/toddler-dies-in-atv-incident-on-icy-lake-that-also-killed-grandfather-in-march/298345721/"),
    ("03/10/2017", "Big Sandy Lake"): dict(victims_text="male (59, McGregor)", circumstances="2015 Polaris Ranger with cab broke through ice 3 in to 1/2 in thick; found inside the cab in 8 ft of water",
                                           sources="https://www.startribune.com/mcgregor-man-dies-after-atv-crashes-through-thin-ice/415951084; " + LI.format("2017-fatalities"),
                                           notes="LakeIce places it on the Sandy River flowage"),
    ("11/25/2017", "Upper Red Lake"): dict(victims_text="female (29-30, Princeton MN) and male (28-29, Stacy MN)", activity="ice fishing",
                                           people_involved="2", nearest_place="Washkish", circumstances="Polaris ATV went through about a mile offshore; reported missing 26 Nov, recovered 27 Nov",
                                           sources="https://www.startribune.com/authorities-identify-anglers-who-drowned-in-upper-red-lake/460588313; " + LI.format("2018-fatalities"),
                                           notes="ages differ by a year between the sheriff and family; LakeIce dates it 20 Nov 2017"),
    ("12/11/2017", "Serpent Lake"): dict(victims_text="male (34, Ironton)", time_local="about 05:30", nearest_place="Crosby",
                                         circumstances="solo snowmobiler went through a spot that had been open water the day before; found in about 45 ft of water",
                                         sources="https://www.startribune.com/snowmobiler-falls-through-ice-near-crosby-minn-dies/463626893/; " + LI.format("2018-fatalities")),
    ("12/15/2017", "Grace Lake"): dict(victims_text="female (23, Bemidji)", people_involved="2", nearest_place="Bemidji",
                                       circumstances="UTV with two riders broke through; the man got out and called 911; she was found by hovercraft",
                                       sources="https://lptv.org/?p=115725; " + LI.format("2018-fatalities")),
    ("12/16/2017", "Rice Lake"): dict(victims_text="female (Cohasset)", time_local="shortly before 18:00", people_involved="2", nearest_place="Cohasset",
                                      circumstances="ATV broke through; the man with her got out and called for help; body recovered 17 Dec",
                                      sources="https://www.startribune.com/woman-dies-man-survives-after-atv-goes-through-ice-near-cohasset/464848083/; " + LI.format("2018-fatalities"),
                                      notes="DNR lists age 52; LakeIce's '23-year-old woman' is a mix-up with Grace Lake"),
    ("04/23/2018", "Prairie Lake"): dict(victims_text="male (82, Wright MN)", time_local="call 13:55", people_involved="2 (son injured)", nearest_place="Floodwood",
                                         circumstances="side-by-side broke through; both pulled out; father died",
                                         sources="https://www.startribune.com/4-wheeler-falls-through-lake-ice-west-of-duluth-man-82-killed-and-son-injured/480672181/",
                                         notes="a DNR boating summary says he died in hospital on 2 Jun 2018"),
    ("11/28/2018", "Winsted Lake"): dict(victims_text="male (52, Winsted)", time_local="call about 18:30",
                                         circumstances="snowmobile went into the water; body found next afternoon",
                                         sources="https://www.startribune.com/snowmobiler-goes-underwater-in-lake-west-of-metro-found-dead/501730391/"),
    ("12/09/2018", "Fish Trap Lake"): dict(victims_text="male (68, Cushing) and male (71, Cushing)", activity="ice fishing", people_involved="2",
                                           nearest_place="Cushing", circumstances="Polaris side-by-side broke through at a pressure ridge; one man found on the surface, one in the cab in 40 ft of water",
                                           sources="https://www.startribune.com/2-men-ice-fishing-in-central-minnesota-die-1-found-next-day-in-sunken-atv/502403301; " + LI.format("2019-fatalities"),
                                           notes="LakeIce misdates it 8 Dec 2019"),
    ("12/24/2018", "White Iron Lake"): dict(victims_text="female (60, Cloquet) and male (60, Cloquet)", people_involved="2 (one snowmobile)",
                                            nearest_place="Ely", circumstances="snowmobile broke through thin ice near Beargrease Island; last seen 21 Dec; found 24 and 26 Dec",
                                            sources="https://www.pineknotnews.com/story/2018/12/28/news/cloquet-couple-found-dead-after-snowmobile-broke-through-ice/357.html",
                                            notes="DNR date is the first recovery"),
    ("11/23/2019", "St. Louis River"): dict(victims_text="male (34, Scanlon)", time_local="about 01:30", nearest_place="Scanlon",
                                            circumstances="fell through river ice south of the Highway 61 bridge; rescue with ropes and a boat failed",
                                            sources="https://www.mprnews.org/story/2019/11/23/man-dies-after-breaking-through-ice-on-northern-minnesota-river"),
    ("02/22/2020", "Olson Lake"): dict(victims_text="male (22, Hoffman MN; NDSU student)", circumstances="snowmobile went into open water",
                                       sources="https://www.echopress.com/news/ndsu-student-dies-in-grant-county-snowmobile-accident"),
    ("12/26/2020", "Kabekona Lake"): dict(victims_text="female (60, Brooklyn Park)", people_involved="3 (family)", activity="ice fishing",
                                          circumstances="2021 Polaris Ranger with enclosed cab broke through into 18 ft of water heading back to their cabin",
                                          sources="https://www.startribune.com/brooklyn-park-woman-dies-after-plunging-through-thin-ice-while-on-atv-in-hubbard-county/573486692; https://www.fox9.com/news/woman-dies-after-atv-falls-through-ice-on-northern-minnesota-lake"),
    ("01/10/2021", "Lake Irving"): dict(victims_text="male (58, Bemidji)", time_local="call about 13:00", nearest_place="Bemidji",
                                        circumstances="pickup went through near the Mississippi River inlet, an area known for unstable ice",
                                        sources="https://www.startribune.com/body-of-driver-whose-pickup-broke-through-lake-ice-in-bemidji-is-recovered/600010009/"),
    ("01/28/2021", "Lemay Lake"): dict(victims_text="male (13)", activity="walking a dog",
                                       circumstances="news: fell into the water while walking his dog; died in hospital",
                                       sources="https://www.startribune.com/authorities-id-boy-13-who-drowned-in-eagan-lake-while-taking-dog-for-a-walk/600018173",
                                       notes="name matched on date, age and county; news describes 'an Eagan lake' and open water, DNR lists Lemay Lake"),
    ("12/24/2021", "Lake Bemidji"): dict(victims_text="male (69, Bemidji)", activity="ice fishing", people_involved="2",
                                         circumstances="truck went through 4-5 in ice near Diamond Point Park; his companion got out; he died at a Fargo ND hospital",
                                         sources="https://www.mprnews.org/story/2021/12/26/man-dies-after-vehicle-breaks-through-ice-on-lake-bemidji"),
    ("01/07/2023", "Otter Tail Lake"): dict(victims_text="male (64, Ottertail)", time_local="about 19:26", people_involved="3",
                                            circumstances="two snowmobiles and an ATV went through on the northeast side; all three pulled out; he died next morning",
                                            sources="https://www.cbsnews.com/amp/minnesota/news/man-killed-when-2-snowmobiles-1-atv-go-through-ice-on-otter-tail-lake"),
    ("12/23/2023", "Big Toad Lake"): dict(victims_text="male (67, Osage)", activity="ice fishing",
                                          circumstances="left home on 22 Dec to fish and did not return (reported 02:05 on 23 Dec); found with his upturned ATV in 4-5 ft of water",
                                          sources="https://www.startribune.com/man-dies-after-falling-through-ice-big-toad-lake/600330377"),
    ("12/28/2023", "Lake of the Woods"): dict(victims_text="male (78, Prairie du Sac WI)", circumstances="tracked 'bomber' vehicle went through the ice",
                                              sources="https://www.startribune.com/lake-of-the-woods-drowning-ice-fishing/600331356"),
    ("01/05/2024", "Cass Lake"): dict(victims_text="male (82, Bemidji)", time_local="about 11:15", people_involved="2 (passenger rescued)",
                                      waterbody="Cass Lake (Pike Bay)", circumstances="Polaris Ranger broke through after warm weather and rain; anglers pulled him out; died at hospital",
                                      sources="https://www.kaxe.org/local-news/2024-01-08/sheriff-ids-man-who-died-after-falling-through-ice-on-cass-county-lake"),
    ("01/12/2024", "Mille Lacs Lake"): dict(victims_text="male (80, Isle)", nearest_place="Isle", activity="ice fishing",
                                            circumstances="vehicle (truck or small SUV) went through about 6 in of ice during a very warm winter",
                                            sources="https://kstp.com/kstp-news/top-news/isle-man-dies-after-vehicle-breaks-through-mille-lacs/"),
    ("12/02/2024", "Markgraf's Lake"): dict(victims_text="male (16)", people_involved="2 (a 12-year-old girl who tried to help also fell in)", nearest_place="Woodbury",
                                            circumstances="fell through thin ice; died 5 Dec 2024 in hospital",
                                            sources="https://www.startribune.com/stillwater-area-high-school-student-dies-days-after-falling-through-ice-in-woodbury/601191871"),
    ("12/09/2024", "Blackwater Lake"): dict(victims_text="male (18, Brainerd)", time_local="about 18:00", people_involved="2 (companion rescued)", nearest_place="Longville",
                                            circumstances="ATV broke through; body recovered next afternoon",
                                            sources="https://lptv.org/18-year-old-who-died-near-longville-after-atv-went-through-ice-identified/"),
    ("03/04/2025", "Cannon Lake"): dict(victims_text="male (58)", nearest_place="Faribault", circumstances="ATV fell through during a blizzard warning; died of hypothermia and drowning",
                                        sources="https://www.aol.com/minnesota-ice-fisherman-suffered-hypothermia-200034087.html", notes="DNR lists age 56; the medical examiner report gives 58"),
    ("02/13/2026", "Mississipi River"): dict(nearest_place="Minneapolis (near the U of M rowing club)", people_involved="2 (a woman who tried to help got back to shore)",
                                             circumstances="fell through river ice in the afternoon; recovered next day in 9 ft of water; name not released",
                                             sources="https://www.startribune.com/man-dies-after-falling-through-ice-on-mississippi-river/601582648"),
    ("02/15/2026", "Hogback Ridge Pond"): dict(nearest_place="Bloomington", people_involved="2 (a man was rescued)",
                                               circumstances="probably the Bass Pond, Bloomington case: a man and a boy broke through about 13:30 on 14 Feb; the boy was found two hours later in 8 ft of water; name not released",
                                               sources="https://www.mprnews.org/story/2026/02/15/two-people-drown-breaking-through-ice-twin-cities",
                                               notes="match to the news report is probable, not confirmed"),
}


def minnesota():
    rows = list(csv.DictReader(open(os.path.join(OUT, "raw", "mn_dnr_ice_fatalities_2015on.csv"))))
    groups = OrderedDict()
    for r in sorted(rows, key=lambda r: r["sdate"]):
        groups.setdefault((r["date"], r["county"], r["waterbody"]), []).append(r)
    out = []
    for (d, county, wb), rs in groups.items():
        m, dd, y = d.split("/")
        ages = ", ".join(str(int(r["age"])) for r in rs)
        typ = rs[0]["type"]
        mode = mode_from_type(typ)
        x = MN_EXTRA.get((d, wb), {})
        notes = [x.get("notes", "")]
        if any("died 3/30" in r["type"] for r in rs):
            notes.append("second victim died 30 Mar 2015")
        if rs[0]["sdate"] != f"{y}-{m}-{dd}":
            notes.append(f"DNR sort date {rs[0]['sdate']}")
        out.append(dict(state="MN", date=f"{y}-{m}-{dd}", time_local=x.get("time_local", ""), county=county,
                        waterbody=x.get("waterbody", wb.replace("Mississipi", "Mississippi")), waterbody_type=wtype(wb), nearest_place=x.get("nearest_place", ""),
                        deaths=len(rs), people_involved=x.get("people_involved", ""),
                        victims=x.get("victims_text") or f"age(s) {ages}",
                        mode=mode, vehicle="no" if mode == "on foot" else ("unknown" if mode == "unknown" else "yes"),
                        activity=x.get("activity", ""), circumstances=x.get("circumstances", typ), alcohol="",
                        source_type="official" + (" + news/lakeice" if x.get("sources") else ""),
                        sources=MN_URL + ("; " + x["sources"] if x.get("sources") else ""), confidence="high",
                        notes="; ".join(n for n in notes if n) + ("; DNR type: " + typ if x.get("circumstances") else "")))
    return out


def R(**k):
    return k


# ---- incidents from WI / MI DNR reports, news and LakeIce (and MN cases missing from the DNR table) ----
OTHER = [
    # ------------------------------ Minnesota (not in the DNR table) ------------------------------
    R(state="MN", date="2025-03-02", county="Big Stone", waterbody="Big Stone Lake", waterbody_type="lake (MN-SD border)", deaths=1,
      victims="male (62, Big Stone City SD)", mode="truck", vehicle="yes", circumstances="pickup broke through the ice",
      source_type="news", sources="https://www.wctrib.com/news/local/south-dakota-man-dies-when-pickup-breaks-through-ice-on-big-stone-lake-in-minnesota",
      confidence="medium", notes="not in the MN DNR ice fatality table (possibly because the victim was a South Dakota resident or the incident was handled as SD)"),
    # ------------------------------ Wisconsin ------------------------------
    R(state="WI", date="2015-01-25", time_local="about 07:00", county="Winnebago", waterbody="Lake Winnebago", nearest_place="Oshkosh", deaths=2,
      victims="male (40, Sussex) and son (8)", mode="car/truck (Jeep)", vehicle="yes", people_involved="2", activity="ice fishing",
      circumstances="Jeep broke through near a 10-in-wide crack about 2 mi east of the Merritt St landing; both died in hospital",
      source_type="news + lakeice", sources="https://www.fox6now.com/news/40-year-old-sussex-man-young-son-die-after-jeep-goes-through-ice-on-lake-winnebago; " + LI.format("jan-2015-fatalities"), confidence="high"),
    R(state="WI", date="2016-02-14", time_local="21:02", county="Walworth", waterbody="Lake Geneva", nearest_place="Town of Linn", deaths=1,
      victims="male (53, IL resident)", mode="snowmobile", vehicle="yes", circumstances="drove into open water", alcohol="unknown",
      source_type="official", sources=WI_SNOW + " (2016 Snowmobile Annual Report, fatality #7); " + LI.format("2016-fatalities"), confidence="high"),
    R(state="WI", date="2016-12-09", date_note="approximate (body recovered 9 Dec 2016)", time_local="911 call 13:15", county="Walworth", waterbody="Lake Como",
      nearest_place="Geneva", deaths=1, victims="male", mode="on foot", vehicle="no", circumstances="walked 200-300 yd onto new, weak ice and fell through",
      source_type="news + lakeice", sources="https://www.dailyherald.com/article/20161209/news/161208773; " + LI.format("2017-fatalities"), confidence="medium",
      notes="LakeIce heads the entry 9 Dec 2015 but the text and news give 2016"),
    R(state="WI", date="2017-01-05", time_local="23:00", county="Barron", waterbody="Rice Lake (inlet at Stump Lake bridge)", nearest_place="Rice Lake", deaths=1,
      victims="male (42, WI resident)", mode="snowmobile", vehicle="yes",
      circumstances="broke through thin ice at the inlet; DNR factors: alcohol, thin ice", alcohol="yes (BAC .216)",
      source_type="official + user", sources=WI_SNOW + " (2017 Snowmobile Annual Report, fatality #3); https://www.cbsnews.com/amp/minnesota/news/snowmobiler-ice-wisconsin/; " + LI.format("2017-fatalities"), confidence="high",
      notes="the user's list dated this January 2023; the DNR report and LakeIce give 5 Jan 2017"),
    R(state="WI", date="2017-01-24", time_local="18:30", county="Washburn", waterbody="Long Lake", nearest_place="Town of Shell Lake", deaths=1,
      victims="male (60)", mode="truck", vehicle="yes", circumstances="driving donuts on the ice; truck went through in 40 ft of water",
      source_type="lakeice", sources=LI.format("2017-fatalities"), confidence="medium", notes="county inferred from Town of Shell Lake"),
    R(state="WI", date="2017-01-25", time_local="went out about 03:00", county="Walworth", waterbody="Lake Geneva", nearest_place="Town of Linn", deaths=1,
      victims="male (60)", mode="on foot", vehicle="no", activity="ice fishing", circumstances="fisherman broke through about 1000 ft off the south shore; found with a drone IR camera",
      source_type="lakeice", sources=LI.format("2017-fatalities"), confidence="medium", notes="LakeIce labels it 'Linn MN'; Lake Geneva and Linn are in Walworth County WI"),
    R(state="WI", date="2017-03-18", time_local="19:22", county="Sawyer", waterbody="Sand Lake", deaths=1, victims="male (68, IL resident)", mode="ATV", vehicle="yes",
      activity="fishing", circumstances="broke through; DNR factor: unsafe ice conditions", alcohol="no result",
      source_type="official", sources=WI_ATV + " (2017 ATV Annual Report, fatality #2)", confidence="high"),
    R(state="WI", date="2018-01-29", county="Columbia", waterbody="Lake Wisconsin", nearest_place="Lodi", deaths=1, victims="male (48, Lodi)", mode="UTV", vehicle="yes",
      circumstances="westbound near the railroad trestle; UTV broke through and sank; reported missing 29 Jan, found next afternoon", alcohol="yes (BAC .237)",
      source_type="official", sources=WI_ATV + " (2018 Recreational Vehicle Annual Report, ATV/UTV fatality #1); https://www.cbs58.com/news/body-of-48-year-old-found-underwater-in-utv-in-wisconsin-river-officials-say", confidence="high",
      notes="news calls it the Wisconsin River; Lake Wisconsin is a Wisconsin River impoundment"),
    R(state="WI", date="2018-03-02", county="Marinette", waterbody="Lake Noquebay", nearest_place="Middle Inlet", deaths=1, victims="male (79)", mode="truck", vehicle="yes",
      circumstances="drove onto the lake from Maple Beach Rd; broke through thin ice near a creek inlet after dark", source_type="lakeice",
      sources=LI.format("2018-fatalities"), confidence="medium"),
    R(state="WI", date="2018-12-29", time_local="about 21:00 (user list)", county="Burnett", waterbody="Webb Lake", deaths=2,
      victims="male (57) and female (56), both listed as WI residents by DNR",
      mode="snowmobile", vehicle="yes", people_involved="2 (on one machine)", circumstances="operator drove over thin ice/open water near the Webb Creek inlet; both broke through",
      alcohol="yes (BAC .083 operator, .141 passenger)", source_type="official + user",
      sources=WI_SNOW + " (2018 Recreational Vehicle Annual Report, snowmobile fatalities #17-18)", confidence="high",
      notes="residency differs between the DNR report (WI) and the user's list (Apple Valley MN)"),
    R(state="WI", date="2019-01-06", time_local="about 15:00", county="Monroe", waterbody="Perch Lake (near the dam, Fisherman's Park)", nearest_place="Sparta", deaths=1,
      victims="male (9)", mode="on foot", vehicle="no", people_involved="2", circumstances="two boys broke through near open water by the dam; the 12-year-old was pulled out with ropes; the 9-year-old died at a Rochester MN hospital",
      source_type="news + lakeice", sources="https://www.cbs58.com/news/9-year-old-dies-brother-survives-after-falling-through-ice-in-sparta; " + LI.format("2019-fatalities"), confidence="high",
      notes="LakeIce dates it 7 Jan 2019"),
    R(state="WI", date="2019-01-21", county="Fond du Lac", waterbody="Lake Winnebago", deaths=1,
      victims="male (55, WI resident)", mode="ATV", vehicle="yes", people_involved="3 machines (2 ATVs, 1 UTV)",
      circumstances="travelling single file at about 35 mph; lead and second ATVs went through; ice about 1-2 in", source_type="official + news",
      sources=WI_ATV + " (2019 Recreational Vehicle Annual Report, ATV/UTV fatality #1); https://www.nbc26.com/news/local-news/man-drowns-after-atv-falls-through-ice-on-lake-winnebago",
      confidence="high"),
    R(state="WI", date="2020-01-05", time_local="about 03:00", county="Oneida", waterbody="Lake Nokomis", deaths=2, victims="male (27, Hustisford) and male (31, Hubertus)", mode="snowmobile",
      vehicle="yes", people_involved="3", circumstances="three snowmobiles went through near a river inlet after warm weather and rain; one rider got out and called 911; trails there were closed for poor ice",
      source_type="news + lakeice", sources="https://www.fox6now.com/news/snowmobilers-who-died-on-oneida-county-lake-idd-residents-of-se-wisconsin; " + LI.format("2020-fatalities"), confidence="high",
      notes="riders were off designated trails"),
    R(state="WI", date="2021-01-19", date_note="approximate (reported 20 Jan 2021)", county="Vilas", waterbody="Catfish Lake", nearest_place="Town of Lincoln (Eagle River)",
      deaths=1, victims="male (40, Tomahawk)", mode="snowmobile", vehicle="yes", circumstances="left the trail onto thin ice and open water",
      source_type="news", sources="https://waow.com/2021/01/20/one-person-dead-after-snowmobile-goes-through-ice", confidence="medium"),
    R(state="WI", date="2023-01-28", date_note="reported missing late 28 Jan; body recovered 29 Jan 2023", county="Dane", waterbody="Lake Waubesa", deaths=1,
      victims="male (45)", mode="ATV", vehicle="yes", activity="ice fishing", circumstances="ATV broke through weak ice",
      source_type="news", sources="https://www.fox6now.com/news/wisconsin-ice-fisherman-atv-dies-lake-waubesa-dane-county", confidence="medium"),
    R(state="WI", date="2024-12-09", date_note="approximate (reported 10 Dec 2024)", county="Brown", waterbody="Green Bay (Suamico shoreline)", waterbody_type="bay",
      nearest_place="Suamico", deaths=1, victims="male (87, De Pere)", mode="unknown", vehicle="unknown", circumstances="fell through the ice",
      source_type="news", sources="https://www.wbay.com/2024/12/10/man-falls-through-ice-green-bay/", confidence="medium", notes="travel mode not checked"),
    R(state="WI", date="2025-01-06", time_local="call about 10:00", county="Marquette", waterbody="Lawrence Lake", nearest_place="Westfield", deaths=1,
      victims="male (82, WI resident)", mode="UTV", vehicle="yes", activity="ice fishing", circumstances="solo; UTV broke through unstable ice; no helmet or seatbelt",
      source_type="news + user", sources="https://www.wmtv15news.com/2025/01/06/ice-fisherman-dead-after-falling-through-ice-lake-marquette-county/", confidence="high"),
    R(state="WI", date="2025-01-25", time_local="about 15:00", county="Waukesha", waterbody="Pewaukee Lake", deaths=1, victims="male (61, WI resident)", mode="UTV",
      vehicle="yes", circumstances="solo; broke through on the north side; recovered after about 37-40 min underwater",
      source_type="news + user", sources="https://www.wisn.com/article/61-year-old-man-dies-after-falling-through-ice-on-pewaukee-lake/63557911", confidence="high"),
    R(state="WI", date="2025-01-30", county="Kenosha", waterbody="Lake Elizabeth", nearest_place="Twin Lakes", deaths=1, victims="male (70, IL resident)",
      mode="UTV/ATV", vehicle="yes", people_involved="3", activity="ice fishing", circumstances="drove into open water mistaken for pooled water; two passengers got out; recovered 31 Jan",
      source_type="news + user", sources="https://abc7chicago.com/post/twin-lakes-wisconsin-missing-man-70-year-old-found-dead-falling-ice-water-atv-police-say/15851719/",
      confidence="high"),
    R(state="WI", date="2025-02-01", county="Fond du Lac", waterbody="Lake Winnebago", deaths=1, victims="male (68, WI resident)", mode="UTV", vehicle="yes",
      people_involved="2", circumstances="UTV broke through amid warm weather and cracks; second occupant treated for hypothermia; five vehicles went through Winnebago that weekend",
      source_type="news + user", sources="https://www.yahoo.com/news/1-dies-1-suffers-hypothermia-143736421.html", confidence="high"),
    R(state="WI", date="2025-12-05", date_note="approximate (body recovered; reported 6 Dec 2025)", county="Taylor", waterbody="Washington Flowage", waterbody_type="flowage",
      nearest_place="Hammel", deaths=1, victims="male (69, Medford)", mode="on foot", vehicle="no", activity="ice fishing",
      circumstances="did not return from ice fishing; found in the flowage, apparently fell through", source_type="news",
      sources="https://www.wearegreenbay.com/news/local-news/body-of-wisconsin-man-recovered-from-lake-reportedly-fell-through-ice-while-fishing/", confidence="medium"),
    R(state="WI", date="2026-01-31", county="Dane", waterbody="Fish Lake", nearest_place="Town of Roxbury", deaths=1, victims="male (59)", mode="ATV", vehicle="yes",
      circumstances="solo; fell through the ice; recovered next morning", alcohol="pending", source_type="official + user", sources=WI_ATV + " (2026 fatality table, #23)", confidence="high"),
    R(state="WI", date="2026-03-23", date_note="died about 5 Apr 2026; the DNR table dates it 26 Mar", time_local="call 16:00", county="Oneida", waterbody="Lake Kaubashine (edge of lake)", nearest_place="Hazelhurst",
      deaths=1, victims="male (58, Hazelhurst)", mode="UTV", vehicle="yes", circumstances="found trapped under a running UTV at the edge of the lake; user list: pinned in open shoreline water while securing a sled",
      alcohol="yes (BAC .144)", source_type="official + news + user", sources=WI_ATV + " (2026 fatality table, #6); https://www.wxpr.org/local-news/2026-04-06/update-hazelhurst-man-dies-in-utv-accident", confidence="medium",
      notes="borderline: not clearly a break-through; keep or drop depending on the definition"),
    R(state="WI", date="2023-02-25", time_local="just before 16:00", county="Adams", waterbody="Lake Camelot (channel, south end)", nearest_place="Town of Rome", deaths=1,
      victims="male passenger (66)", mode="UTV", vehicle="yes", people_involved="2 (driver, 64, helped out by bystanders)", circumstances="UTV broke through; passenger recovered by Rome fire department",
      source_type="news", sources="https://www.wsaw.com/2023/02/26/utv-breaks-through-ice-adams-county-passenger-killed/", confidence="high"),
    R(state="WI", date="2024-02-27", time_local="call 15:38", county="Iron", waterbody="Turtle-Flambeau Flowage", waterbody_type="flowage", nearest_place="Town of Mercer", deaths=1,
      victims="male (78)", mode="UTV", vehicle="yes", circumstances="UTV broke through; divers found him next day in about 15 ft of water",
      source_type="news", sources="https://www.wxpr.org/local-news/2024-02-29/body-recovered-after-utv-rider-plunges-through-the-ice-in-iron-county; https://www.wjfw.com/news/man-dies-after-falling-through-ice-on-utv-in-mercer-on-tuesday/article_71fcc1d8-d74d-11ee-b0e2-7f0ffcde270f.html",
      confidence="high", notes="age from WJFW"),
    R(state="WI", date="2024-12-01", date_note="left home 13:00 on 1 Dec; found about 16:00 on 2 Dec 2024", county="Douglas", waterbody="Woodstock Bay (Superior)", waterbody_type="bay",
      nearest_place="Superior", deaths=1, victims="male (78, Duluth MN; retired Lutheran pastor)", mode="on foot (ice skates)", vehicle="no", activity="ice skating",
      circumstances="went skating and fell through", source_type="news",
      sources="https://www.startribune.com/search-on-for-duluth-man-who-left-home-to-go-ice-skating-on-bay/601189606", confidence="high"),
    R(state="WI", date="2025-01-19", date_note="reported missing shortly after 00:15 on 19 Jan; found after a nine-hour search", county="Ashland", waterbody="Chequamegon Bay (Lake Superior)",
      waterbody_type="bay", nearest_place="Ashland", deaths=1, victims="male (20, Ashland)", mode="snowmobile", vehicle="yes", activity="on the way to join an ice-fishing group",
      circumstances="apparently went through on a snowmobile; found in open water", source_type="news",
      sources="https://www.yahoo.com/news/man-found-dead-wisconsin-chequamegon-183651807.html; https://wdio.com/?p=527936", confidence="high"),
    R(state="WI", date="2025-02-27", time_local="call about 15:00", county="Douglas", waterbody="Kimballs Bay (St. Louis River)", waterbody_type="river bay", nearest_place="Superior (Billings Park)",
      deaths=1, victims="1 person (name and age not found)", mode="UTV", vehicle="yes", people_involved="2 (one got out)",
      circumstances="UTV went through after warm weather; body found inside the vehicle in 14 ft of water about 19:00", source_type="news",
      sources="https://wdio.com/?p=543339; https://old.fox21online.com/?p=2586901", confidence="high",
      notes="the Superior death among the five 2024-25 WI ice deaths counted by Wisconsin Watch"),
    # ------------------------------ Michigan ------------------------------
    R(state="MI", date="2015-01-14", county="Ottawa", waterbody="Millhouse Bayou (under a road bridge)", waterbody_type="bayou", nearest_place="Grand Haven Township", deaths=1,
      victims="boy (14)", mode="on foot", vehicle="no", circumstances="did not come home from school; broke through thin ice under a bridge", source_type="lakeice",
      sources=LI.format("jan-2015-fatalities"), confidence="medium"),
    R(state="MI", date="2015-01-16", county="Delta", waterbody="Little Bay de Noc", waterbody_type="bay", deaths=1, victims="male (66, Escanaba)", mode="ATV", vehicle="yes",
      activity="ice fishing", circumstances="broke through on a four-wheeler, probably towing a shanty; near an active pressure ridge", source_type="lakeice",
      sources=LI.format("jan-2015-fatalities"), confidence="medium"),
    R(state="MI", date="2015-01-29", county="Bay", waterbody="Saginaw Bay ('hot ponds' at a power-plant outlet)", waterbody_type="bay", nearest_place="Bay City", deaths=1,
      victims="male (48)", mode="snowmobile", vehicle="yes", people_involved="2", circumstances="two snowmobilers drove into open/thin water at the warm outflow; one rescued",
      source_type="lakeice", sources=LI.format("jan-2015-fatalities"), confidence="medium"),
    R(state="MI", date="2016-02-01", time_local="10:37", county="Oakland", waterbody="Alderman Lake", nearest_place="Highland Township", deaths=2,
      victims="male (30) and son (4)", mode="on foot", vehicle="no", activity="ice fishing",
      circumstances="broke through about 8 ft from shore while heading in; father went back in for his son; warm spell", source_type="news + lakeice",
      sources="https://weather.com/news/news/father-son-die-michigan-lake-ice; " + LI.format("2016-fatalities"), confidence="high"),
    R(state="MI", date="2016-02-13", time_local="about 20:00", county="Montcalm", waterbody="Crystal Lake", deaths=2, victims="male (52) and female (25; died a week later)",
      mode="ORV", vehicle="yes", people_involved="4", circumstances="after a winter-festival fireworks show, the ORV slid into a fenced, cut hole used for a cold-water plunge; two back-seat passengers escaped",
      source_type="lakeice", sources=LI.format("2016-fatalities"), confidence="medium", notes="into a man-made hole, not a break-through"),
    R(state="MI", date="2016-12-16", time_local="about 18:30-19:00", county="Montmorency", waterbody="rural lake on Town Line Lakes Road (name not given)", nearest_place="Vienna Township",
      deaths=1, victims="male (69)", mode="on foot", vehicle="no", activity="ice fishing", circumstances="broke through new December ice; the witness drove 7 mi to get a phone signal",
      source_type="news + lakeice", sources="https://upnorthlive.com/news/local/man-dies-after-falling-through-ice-on-lake-in-montmorency-county; " + LI.format("2017-fatalities"), confidence="high"),
    R(state="MI", date="2016-12-17", county="Otsego", waterbody="Big Bear Lake", nearest_place="Charlton Township", deaths=1, victims="male (61, Charlton Township)", mode="on foot", vehicle="no",
      activity="ice fishing", circumstances="fishing alone; found after others saw his snow-covered vehicle and bait bucket", source_type="news + lakeice",
      sources="https://www.9and10news.com/2016/12/19/otsego-county-emergency-responders-talk-safety-during-ice-rescues/; " + LI.format("2017-fatalities"), confidence="medium"),
    R(state="MI", date="2017-01-25", time_local="911 call 13:20", county="Macomb", waterbody="Lake St. Clair (Anchor Bay)", nearest_place="New Haven", deaths=1,
      victims="male", mode="on foot", vehicle="no", activity="ice fishing", circumstances="fishing a few hundred yards beyond others after 9 days above freezing",
      source_type="lakeice", sources=LI.format("2017-fatalities"), confidence="medium"),
    R(state="MI", date="2017-02-10", time_local="20:30", county="Antrim", waterbody="Lake Skegemog", nearest_place="Milton Township (Williamsburg)", deaths=1,
      victims="male (34)", mode="snowmobile", vehicle="yes", activity="ice fishing", circumstances="snowmobile tracks led into open water, probably the narrows to Elk Lake",
      source_type="news + lakeice", sources=LI.format("2017-fatalities"), confidence="medium"),
    R(state="MI", date="2018-01-16", time_local="23:52", county="Midland", waterbody="Sanford Lake", deaths=1, victims="male (58)", mode="UTV", vehicle="yes",
      circumstances="solo; broke through about 300 ft from shore; lights seen going under", source_type="lakeice", sources=LI.format("2018-fatalities"), confidence="medium"),
    R(state="MI", date="2018-02-04", time_local="about 09:30", county="Huron", waterbody="Saginaw Bay (off Fairhaven Township)", waterbody_type="bay", nearest_place="Fairhaven Township", deaths=2,
      victims="male (73, Fowlerville) and male (69, Caro)", mode="ATV", vehicle="yes", people_involved="2", activity="ice fishing",
      circumstances="voicemail to a friend said they had fallen through; ATV and shanty found in about 4 ft of water; repeated thaws before", source_type="news + lakeice",
      sources="https://www.wkar.org/community/2018-02-05/two-fisherman-dead-after-falling-through-ice-in-saginaw-bay; " + LI.format("2018-fatalities"), confidence="high", notes="LakeIce dates it 3 Feb"),
    R(state="MI", date="2018-03-07", county="Gogebic", waterbody="Thousand Island Lake", deaths=1, victims="male (55)", mode="skid steer", vehicle="yes",
      circumstances="skid steer broke through", source_type="lakeice", sources=LI.format("2018-fatalities"), confidence="medium"),
    R(state="MI", date="2018-03-19", time_local="about 09:00", county="unknown", waterbody="Beaver Pond Lake", waterbody_type="lake", deaths=1, victims="male (52)", mode="truck",
      vehicle="yes", circumstances="drove about 20 yd from shore before breaking through", source_type="lakeice", sources=LI.format("2018-fatalities"), confidence="low",
      notes="location as given by LakeIce ('Beaver Pond, MI'); not confirmed"),
    R(state="MI", date="2018-12-09", time_local="about 21:00", county="Kent", waterbody="pond at Battjes Park", waterbody_type="pond", nearest_place="Wyoming", deaths=1,
      victims="female (38)", mode="on foot", vehicle="no", activity="walking a dog", circumstances="dog came home wet; she was found under the ice",
      source_type="lakeice", sources=LI.format("2019-fatalities"), confidence="medium"),
    R(state="MI", date="2019-01-04", time_local="10:30", county="Alpena", waterbody="Long Lake", deaths=1, victims="female (60)", mode="snowmobile", vehicle="yes",
      people_involved="2 (+ responders who broke through)", circumstances="broke through about 200 yd out; companion and responders also went through; recovered by airboat",
      source_type="lakeice", sources=LI.format("2019-fatalities"), confidence="medium"),
    R(state="MI", date="2019-02-01", county="Livingston", waterbody="canal between Sandy Bottom and Dollar lakes", waterbody_type="canal", nearest_place="Green Oak Township",
      deaths=1, victims="male (67, New Hudson)", mode="snowmobile", vehicle="yes", people_involved="2", circumstances="broke through on a canal; pulled out by his companion, died of cardiac arrest",
      source_type="news + lakeice", sources="https://www.whmi.com/news/article/snowmobile-man-ice-sandy-bottom-lake; " + LI.format("2019-fatalities"), confidence="medium"),
    R(state="MI", date="2019-02-09", county="Osceola", waterbody="Muskegon River", waterbody_type="river", nearest_place="Evart", deaths=1, victims="boy (15)", mode="on foot",
      vehicle="no", people_involved="3", circumstances="three teens broke through; two got out; body found four months later 3.4 mi downstream",
      source_type="lakeice", sources=LI.format("2019-fatalities"), confidence="medium"),
    R(state="MI", date="2019-02-13", time_local="20:30", county="unknown (Greenville area: Kent or Montcalm)", waterbody="Lincoln Lake", nearest_place="Greenville", deaths=1, victims="male (29)", mode="snowmobile",
      vehicle="yes", people_involved="2", circumstances="broke through a weak spot off a point; companion called 911", source_type="lakeice", sources=LI.format("2019-fatalities"),
      confidence="medium", notes="LakeIce gives 'Greenville MI, Lincoln Lake' without a county"),
    R(state="MI", date="2020-02-25", county="Muskegon", waterbody="Lake Michigan (shelf ice)", nearest_place="Muskegon", deaths=1, victims="male (31)", mode="on foot",
      vehicle="no", circumstances="walked onto shoreline ice formations to watch the sunset and broke through", source_type="lakeice", sources=LI.format("2020-fatalities"),
      confidence="medium"),
    R(state="MI", date="2020-12-17", date_note="approximate (reported 18 Dec 2020)", county="Menominee", waterbody="Shakey Lakes", nearest_place="Lake Township", deaths=1,
      victims="male (67, Stephenson)", mode="on foot", vehicle="no", activity="ice fishing", circumstances="boot prints out onto the ice and none back",
      source_type="news", sources="https://eu.detroitnews.com/story/news/local/michigan/2020/12/18/ice-fisherman-drowns-upper-peninsula-lake/115184816", confidence="high"),
    R(state="MI", date="2020-12-30", date_note="approximate; removed from life support 31 Dec 2020", county="Oakland", waterbody="Lake George", nearest_place="Addison Township",
      deaths=1, victims="male (66, Livonia)", mode="on foot", vehicle="no", people_involved="2 (with 15-year-old grandson)", activity="ice fishing",
      circumstances="fell through while drilling holes; neither wore a life jacket", source_type="news",
      sources="https://www.cbsnews.com/amp/detroit/news/man-fall-ice-oakland-county-lake", confidence="medium"),
    R(state="MI", date="2021-01-23", date_note="approximate (reported 24 Jan 2021)", county="Oakland", waterbody="Wolverine Lake", deaths=1, victims="male (26, Wixom)",
      mode="snowmobile", vehicle="yes", circumstances="snowmobile broke through; under water about an hour",
      source_type="news", sources="https://www.clickondetroit.com/news/local/2021/01/24/no-ice-is-safe-ice-police-issue-warning-after-snowmobile-rider-killed-breaking-through-ice-on-wolverine-lake/",
      confidence="high"),
    R(state="MI", date="2021-02-26", county="Lenawee", waterbody="Durfee Lake", nearest_place="Medina Township", deaths=1, victims="male (22, Hudson)", mode="on foot",
      vehicle="no", people_involved="4", activity="checking ice for fishing", circumstances="four friends fell through; three got out; credited with saving a friend",
      source_type="news", sources="https://www.13abc.com/2021/02/27/divers-recover-body-of-man-who-fell-through-ice-on-durfee-lake-in-lenawee-county/", confidence="high"),
    R(state="MI", date="2021-03-01", county="Eaton", waterbody="Tamarack Lake", deaths=1, victims="male (41, South Boardman)", mode="on foot", vehicle="no",
      activity="ice fishing", circumstances="fishing alone; fell through", source_type="news",
      sources="https://www.wlns.com/news/michigan/breaking-dive-team-aero-med-respond-to-lake-in-eaton-county/", confidence="medium", notes="news spells the lake 'Tamarock'"),
    R(state="MI", date="2024-02-22", time_local="16:00", county="Schoolcraft", waterbody="Indian Lake", deaths=1, victims="male (15, MI resident)", mode="snowmobile", vehicle="yes",
      circumstances="snowmobile through the ice", alcohol="none", source_type="official", notes="the DNR's 2023-24 summary PDF gives 19 Feb 2024; one news report mentions recovery of 'the other teen', not checked",
      sources="https://www.michigan.gov/dnr/things-to-do/snowmobiling/snowmobile-fatality-reports/snowmobile-fatalities-2023-24", confidence="high"),
    R(state="MI", date="2024-02-26", time_local="dispatch 21:09", county="Mecosta", waterbody="Little Bass Lake", nearest_place="Martiny Township", deaths=1,
      victims="male (59, Mecosta)", mode="on foot", vehicle="no", activity="ice fishing", circumstances="went through unstable ice after warm weather; found by family",
      source_type="news", sources="https://www.woodtv.com/news/michigan/deputies-man-dies-after-falling-through-ice-on-mecosta-county-lake/", confidence="high"),
    R(state="MI", date="2025-03-12", time_local="about 14:00", county="Livingston", waterbody="Lake Chemung", nearest_place="Genoa Township", deaths=1,
      victims="male (90, Howell)", mode="on foot (wind sail board)", vehicle="no", activity="ice windsurfing", circumstances="fell through honeycombed ice; rescuers could not reach him over the ice; lifted out by a Coast Guard helicopter",
      source_type="news", sources="https://www.detroitnews.com/story/news/local/michigan/2025/03/13/man-dies-fall-ice-livingston-lake/82363342007/", confidence="medium"),
    R(state="MI", date="2025-12-06", county="Kalkaska", waterbody="Island Lake", nearest_place="Kalkaska Township", deaths=2,
      victims="male (22) and a 13-year-old boy", mode="on foot", vehicle="no", people_involved="3 (a 14-year-old survived)", circumstances="fell through the ice",
      source_type="news", sources="https://www.clickondetroit.com/news/local/2025/12/08/two-dead-ages-13-and-22-after-falling-through-ice-on-michigan-lake/", confidence="high"),
    R(state="MI", date="2025-12-13", county="Mason", waterbody="Round Lake", deaths=2, victims="two men (Grand Haven; ages not released)", mode="snowmobile",
      vehicle="yes", circumstances="snowmobiles through the ice; found in about 6 ft of water", source_type="official + news",
      sources="https://www.michigan.gov/dnr/things-to-do/snowmobiling/snowmobile-fatality-reports/snowmobile-fatalities-2025-26; https://www.nbcchicago.com/news/local/2-snowmobilers-die-after-falling-through-ice-in-michigan/3863052/",
      confidence="high"),
    R(state="MI", date="2026-01-21", date_note="call about 17:20 on a Wednesday; reported 22 Jan 2026", time_local="about 17:20", county="Clinton", waterbody="private pond off Clintonia Rd",
      waterbody_type="pond", nearest_place="Westphalia Township", deaths=2, victims="male (50) and girl (5)", mode="UTV", vehicle="yes", circumstances="UTV broke through; both died at hospital",
      source_type="news", sources="https://www.cbsnews.com/detroit/news/man-5-year-old-girl-both-dead-after-falling-through-ice-in-mid-michigan/", confidence="high"),
    R(state="MI", date="2026-03-05", county="Clinton", waterbody="Lake Victoria", deaths=1, victims="male (74, Laingsburg)", mode="on foot", vehicle="no", activity="ice fishing",
      circumstances="went through; pulled out and died at hospital", source_type="news",
      sources="https://www.wilx.com/2026/03/05/laingsburg-man-dies-after-falling-through-ice-while-fishing/", confidence="high"),
    R(state="MI", date="2026-03-23", county="Iosco", waterbody="old quarry", waterbody_type="quarry", nearest_place="Sherman Township (Tawas area)", deaths=1, victims="male (67)",
      mode="on foot", vehicle="no", people_involved="2", activity="ice fishing", circumstances="two men fell through several times trying to reach shore; 71-year-old rescued",
      source_type="news", sources="https://www.clickondetroit.com/news/local/2026/03/25/ice-fisher-drowns-in-iosco-county/", confidence="high"),
    R(state="MI", date="2018-02-17", time_local="evening", county="Gladwin", waterbody="Lake Lancer", waterbody_type="reservoir", nearest_place="Butman Township", deaths=1, victims="female (58)",
      mode="ATV", vehicle="yes", people_involved="2 (driver, 63, rescued after about 20 min)", circumstances="ATV broke through and sank", source_type="news",
      sources="https://fox17online.com/2018/02/18/woman-dies-and-man-hurt-when-atv-falls-through-ice/", confidence="high"),
    R(state="MI", date="2020-02-29", county="Iosco", waterbody="Tawas Bay (Lake Huron)", waterbody_type="bay", nearest_place="Tawas City", deaths=1, victims="male (61)", mode="ATV", vehicle="yes",
      activity="ice fishing", circumstances="drove his ATV onto ice that investigators found was about 1 in thick", source_type="news",
      sources="https://www.audacy.com/wwjnewsradio/articles/news/state-police-fisherman-dead-after-falling-through-ice", confidence="high"),
    R(state="MI", date="2021-01-21", county="Delta", waterbody="Big Bay de Noc (Lake Michigan)", waterbody_type="bay", nearest_place="Garden", deaths=1, victims="male (64, Garden)", mode="ORV", vehicle="yes",
      activity="ice fishing", circumstances="hit open water at a pressure crack opened by high winds; ice around it 4-5 in (DNR)", source_type="news",
      sources="https://www.clickondetroit.com/news/michigan/2021/01/23/ice-fisherman-drowns-in-lake-michigan-in-upper-peninsula/", confidence="high"),
    R(state="MI", date="2023-02-18", time_local="call 07:10", county="Delta", waterbody="Little Bay de Noc (mouth of the Escanaba River)", waterbody_type="bay", nearest_place="Escanaba", deaths=1,
      victims="male (65, Gladstone)", mode="UTV (side-by-side)", vehicle="yes", people_involved="2 (passenger got out)", activity="ice fishing",
      circumstances="enclosed side-by-side went through a crack that had refrozen thinly overnight", source_type="news",
      sources="https://www.wnmufm.org/accidents/2023-02-21/gladstone-man-drowns-when-his-orv-falls-through-ice-in-delta-county", confidence="high"),
    R(state="MI", date="2024-01-21", time_local="morning", county="Arenac", waterbody="Saginaw Bay (off Pine River State Access)", waterbody_type="bay", nearest_place="Pine River access", deaths=1, victims="male (59, Saginaw)",
      mode="unknown", vehicle="unknown", activity="ice fishing", circumstances="went through the ice", source_type="news",
      sources="https://www.abc12.com/news/local/saginaw-man-dies-after-falling-through-the-ice-sunday-morning/article_77b89ec4-b896-11ee-a2c0-af153451eee6.html", confidence="medium"),
    R(state="MI", date="2024-02-06", county="Iosco", waterbody="Loud Dam Pond (Au Sable River)", waterbody_type="reservoir", nearest_place="Loud Dam", deaths=1, victims="male", mode="unknown", vehicle="unknown",
      circumstances="fell through near the dam after recent warm weather", source_type="news",
      sources="https://www.abc12.com/news/local/man-dies-after-falling-through-the-ice-in-iosco-county-on-tuesday/article_d0ef40ba-c52f-11ee-99ce-4731308632ca.html", confidence="medium"),
    R(state="MI", date="2024-02-25", time_local="20:43", county="Delta", waterbody="Little Bay de Noc (1 mi off the Days River)", waterbody_type="bay", nearest_place="Gladstone", deaths=1,
      victims="male (44, South Carolina)", mode="snowmobile", vehicle="yes", people_involved="6 (4 in the water)", circumstances="a group of snowmobiles went through the ice", source_type="news",
      sources="https://www.wnmufm.org/accidents/2024-02-26/thin-ice-claims-snowmobilers-life-in-delta-county", confidence="high", notes="not in the MI DNR 2023-24 snowmobile table as read here"),
    R(state="MI", date="2025-03-10", time_local="14:33", county="Genesee", waterbody="pond off Canter Creek Trail", waterbody_type="pond", nearest_place="Grand Blanc Township", deaths=1, victims="male (84, Grand Blanc)",
      mode="on foot", vehicle="no", people_involved="2 (an 81-year-old was rescued)", activity="ice fishing", circumstances="fell through about 60 ft from shore; his companion fell in trying to help", source_type="news",
      sources="https://www.wnem.com/2025/03/10/police-84-year-old-man-dies-after-falling-through-ice-grand-blanc-twp/", confidence="high"),
    R(state="MI", date="2025-03-12", time_local="between 14:30 and 18:10", county="Montcalm", waterbody="Spruce Lake", nearest_place="Maple Valley Township", deaths=1, victims="male (81, Coral; a pastor)", mode="on foot",
      vehicle="no", activity="working on his dock", circumstances="found under the ice 20 yd from shore in 12 ft of water; warm weather", source_type="news",
      sources="https://www.yahoo.com/news/man-81-dies-falling-ice-195707753.html", confidence="high"),
    # ------------------------------ North Dakota ------------------------------
    R(state="ND", date="2016-02-20", time_local="07:53", county="unknown (Fort Berthold Reservation)", waterbody="Lake Sakakawea (Skunk Creek Bay)", waterbody_type="reservoir",
      deaths=1, victims="male passenger", mode="ATV", vehicle="yes", people_involved="2 riders + 2 rescuers who also fell through",
      circumstances="four-wheeler broke through after a week above freezing; driver saved, passenger went under the ice", source_type="lakeice",
      sources=LI.format("2016-fatalities"), confidence="medium"),
    R(state="ND", date="2020-12-15", date_note="approximate (body recovered; reported 16 Dec 2020)", county="Ramsey", waterbody="Lake Irvine", nearest_place="Churchs Ferry",
      deaths=1, victims="male (32)", mode="snowmobile", vehicle="yes", circumstances="snowmobile went through about 3 in of ice; ruled accidental drowning",
      source_type="news", sources="https://www.kfyrtv.com/2020/12/16/snowmobiler-dies-after-falling-through-ice-on-ramsey-county-lake/", confidence="high"),
    R(state="ND", date="2025-03-02", county="Richland", waterbody="Grass Lake", deaths=1, victims="male (70, Mapleton)", mode="car/truck", vehicle="yes",
      circumstances="vehicle went through while driving south on the lake; found in about 12 ft of water", source_type="news",
      sources="https://www.valleynewslive.com/2025/03/04/one-person-dead-after-vehicle-went-through-ice-grass-lake-richland-county-sheriff-provides-safety-tips/",
      confidence="high"),
]

LEADS = [
    dict(state="WI", lead="Wisconsin Watch counts 7 WI ice deaths over the five winters 2019-20 to 2023-24; the dataset has 6 (Nokomis x2, Catfish, Waubesa, Camelot, Turtle-Flambeau), so about one is missing",
         sources="https://wisconsinwatch.org/2026/01/wisconsin-lakes-thin-ice-falls-frozen-winter-warm-weather-danger-madison/"),
    dict(state="WI", lead="Names not released: Lake Waubesa (Jan 2023, 45), Lake Camelot (Feb 2023, 66), Turtle-Flambeau (Feb 2024, 78), Kimballs Bay (Feb 2025), the 2024-25 UTV deaths on Lawrence, Pewaukee, Elizabeth and Winnebago lakes",
         sources="see sources column of each row"),
    dict(state="WI", lead="WI 2020-2025 annual reports give totals, not per-incident tables; WI keeps no count of deaths on foot", sources=WI_ATV + "; " + WI_SNOW),
    dict(state="MN", lead="Names not found: Rainy Lake (Apr 2023, 52), Lake of the Isles (Jan 2024, 40), Lake Independence (Feb 2024, 72), Lake Minnetonka (Dec 2025, 69), Mississippi River and Bloomington pond (Feb 2026, not released), Aitkin pond (Mar 2023, 6), Stearns manure pit (Feb 2017, 56)",
         sources="https://dnr.state.mn.us/safety/ice/ice-fatalities.html"),
    dict(state="MI", lead="Stanton Lake near Imlay City (Lapeer County): a man (49) found on a Thursday morning in an open hole in about 2 in of ice; date not found",
         sources="https://www.cbsnews.com/detroit/news/man-dies-while-ice-fishing-in-thumb"),
    dict(state="MI", lead="Lake Erie (Brest Bay, near Monroe): first-person account of three men drowning after falling through while ice fishing; date not found",
         sources="https://www.yahoo.com/lifestyle/pets-animals/articles/ice-gave-way-without-warning-153756540.html"),
    dict(state="MI", lead="Undated CBS Detroit reports to check: 'Body of Michigan man, 38, found in icy pond'; 'Coast Guard searching for operator of snowmobile found upside down near Pointe Mouille'",
         sources="https://www.cbsnews.com/detroit/news/divers-recover-body-of-missing-snowmobiler-from-lake-in-western-michigan/; https://www.cbsnews.com/detroit/news/body-found-missing-michigan-man-icy-pond"),
    dict(state="MI", lead="No Michigan ice deaths found for winter 2021-22 and only one for 2022-23, so cases are probably still missing; MI DNR snowmobile summaries 2015-16 to 2022-23 (except 2019-20) were not found online",
         sources="https://www.michigan.gov/dnr/things-to-do/snowmobiling/snowmobile-fatality-reports"),
    dict(state="ND", lead="ND has no state ice-fatality list; only three deaths found (2016, 2020, 2025). Shadehill Lake (Jan 2015, LakeIce 'Lemon ND') is in South Dakota and is excluded",
         sources=LI.format("jan-2015-fatalities")),
]


def season(date):
    y, m = int(date[:4]), int(date[5:7])
    w = y + (m >= 7)
    return f"{w - 1}-{str(w)[2:]}"


def main():
    rows = minnesota() + OTHER
    for r in rows:
        r.setdefault("waterbody_type", wtype(r["waterbody"]))
        r["season"] = season(r["date"])
        r["deaths"] = int(r["deaths"])
    rows.sort(key=lambda r: (r["date"], r["state"]))
    for i, r in enumerate(rows, 1):
        r["incident_id"] = f"{r['state']}-{r['date']}-{i:03d}"
    p = os.path.join(OUT, "white_ice_at_fatalities.csv")
    ice = {r["incident_id"]: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
    for r in rows:
        r.update({c: ice.get(r["incident_id"], {}).get(c, "") for c in ICE})
    with open(os.path.join(OUT, "ice_fatalities_2015_2026.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS + ICE)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLS + ICE})
    pn = os.path.join(OUT, "private", "victim_names.csv")
    if os.path.exists(pn):
        nm = {(r["state"], r["date"], r["waterbody"]): r["victims_named"] for r in csv.DictReader(open(pn))}
        with open(os.path.join(OUT, "private", "ice_fatalities_with_names.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS + ICE)
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in COLS + ICE} | {"victims": nm.pop((r["state"], r["date"], r["waterbody"]), r["victims"])})
        assert not nm, f"names without a matching incident: {list(nm)}"
    with open(os.path.join(OUT, "ice_fatalities_leads.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["state", "lead", "sources"])
        w.writeheader()
        w.writerows(LEADS)
    import collections
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["state"]][0] += 1
        by[r["state"]][1] += r["deaths"]
    print(f"{len(rows)} incidents, {sum(r['deaths'] for r in rows)} deaths;", {k: f"{v[0]} incidents / {v[1]} deaths" for k, v in sorted(by.items())})
    print("vehicle:", collections.Counter(r["vehicle"] for r in rows), "| confidence:", collections.Counter(r["confidence"] for r in rows))


if __name__ == "__main__":
    main()
