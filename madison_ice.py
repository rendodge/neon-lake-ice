"""Freeze and thaw dates for Lakes Mendota and Monona, including winters that froze more than once.

Source: Wisconsin State Climatology Office, lake-ice history tables (one row per ice period).
Output: data/ntl/madison_ice_periods.csv (lake, winter = January year, ice_on, ice_off)
"""
import csv
import datetime as dt
import html
import re
import urllib.request

URL = "https://climatology.nelson.wisc.edu/first-order-station-climate-data/madison-climate/lake-ice/history-of-ice-freezing-and-thawing-on-lake-{}/"


def date(text, autumn):
    k = re.match(r"([A-Z][a-z]+) (\d+)", text)
    if not k:
        return ""
    month = dt.datetime.strptime(k[1], "%B").month
    return dt.date(autumn if month >= 8 else autumn + 1, month, int(k[2])).isoformat()


rows = []
for lake in ("mendota", "monona"):
    req = urllib.request.Request(URL.format(lake), headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=60).read().decode()
    for r in re.findall(r"<tr.*?</tr>", page, flags=re.S):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<t[dh].*?</t[dh]>", r, flags=re.S)]
        if len(c) >= 3 and re.match(r"\d{4}-\d\d", c[0]):
            y = int(c[0][:4])
            rows.append([lake, y + 1, date(c[1], y), date(c[2], y)])
with open("data/ntl/madison_ice_periods.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["lake", "winter", "ice_on", "ice_off"])
    w.writerows(sorted(rows))
for lake in ("mendota", "monona"):
    n = [r[1] for r in rows if r[0] == lake]
    print(lake, len(set(n)), "winters; froze more than once in", sorted({w for w in n if n.count(w) > 1}))
