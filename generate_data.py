"""
Dummy marketing data generator for the Improvado TCS dashboard recreation.

Only uses the Python standard library. Running it:
  1. writes data/marketing_daily.csv  (one row per day x ad set, 2022-01-01 .. 2023-12-31)
  2. builds dashboard.html from dashboard_template.html with the data embedded

Model per row:
  impressions = base * seasonality(month) * weekday * trend * flight * events * noise
  clicks      = impressions * CTR      (CTR has its own noise + story effects)
  spend       = impressions/1000 * CPM (paid) or clicks * CPC (search)  -- 0 for organic
  conversions = clicks * CVR
  video_views = impressions * view-rate (video-capable placements only)

Story baked into the data (so the dashboard has something to say):
  * Q4 seasonality with a Black Friday / Cyber Week spike (Nov 15 - Dec 2)
  * "Insights 2.0" product launch flight in Apr-May 2023
  * Facebook creative fatigue: CTR decays Jun-Aug 2023, recovers after a Sep refresh
  * LinkedIn ABM program launched Jan 2023 (no 2022 baseline -> "-" in % change)
  * Programmatic budget trimmed in Q3 2023 and shifted into Paid Search
  * Organic search grows steadily all year (SEO content program)
"""
import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
ROOT = Path(__file__).parent
START, END = date(2022, 1, 1), date(2023, 12, 31)

# channel, source, campaign, ad set, base daily impressions, CTR, cost model, cost value,
# CVR (conv/click), video view rate, active from, active to
AD_SETS = [
    # ---------------- Programmatic ----------------
    ("Programmatic", "Amazon Ad Server (Sizmek)", "Always-On Brand Awareness", "Display - Contextual Tech", 210000, 0.0018, "cpm", 7.5, 0.012, 0.00, None, None),
    ("Programmatic", "Amazon Ad Server (Sizmek)", "Always-On Brand Awareness", "Display - In-Market B2B", 160000, 0.0022, "cpm", 9.0, 0.015, 0.00, None, None),
    ("Programmatic", "StackAdapt", "Site Retargeting - 30 Day", "Native - Blog Visitors", 90000, 0.0042, "cpm", 11.0, 0.030, 0.00, date(2022, 3, 1), None),
    ("Programmatic", "StackAdapt", "Customer Stories Video", "CTV - Decision Makers", 70000, 0.0009, "cpm", 24.0, 0.010, 0.62, date(2022, 3, 1), None),
    ("Programmatic", "Google Display & Video 360", "Customer Stories Video", "YouTube - TrueView In-Stream", 150000, 0.0035, "cpm", 12.0, 0.010, 0.31, None, None),
    ("Programmatic", "Google Display & Video 360", "Site Retargeting - 30 Day", "Display - Cart Abandoners", 60000, 0.0058, "cpm", 10.0, 0.042, 0.00, None, None),
    ("Programmatic", "Google Display & Video 360", "Insights 2.0 Product Launch", "Display - Launch Prospecting", 260000, 0.0021, "cpm", 8.0, 0.014, 0.00, date(2023, 4, 3), date(2023, 5, 31)),
    # ---------------- Paid Search -----------------
    ("Paid Search", "Google Search Ads 360", "Brand Search - Defensive", "Exact - Brand Terms", 18000, 0.112, "cpc", 1.10, 0.085, 0.00, None, None),
    ("Paid Search", "Google Search Ads 360", "Non-Brand Search - Category", "Phrase - Marketing Analytics", 42000, 0.034, "cpc", 4.20, 0.038, 0.00, None, None),
    ("Paid Search", "Google Search Ads 360", "Competitor Conquest", "Exact - Competitor Names", 15000, 0.041, "cpc", 6.80, 0.029, 0.00, None, None),
    ("Paid Search", "Google Search Ads 360", "Insights 2.0 Product Launch", "Broad - New Feature Terms", 26000, 0.048, "cpc", 3.40, 0.045, 0.00, date(2023, 4, 3), date(2023, 5, 31)),
    ("Paid Search", "Google Search Ads 360", "Black Friday / Cyber Week", "Phrase - Deal Terms", 38000, 0.052, "cpc", 2.90, 0.061, 0.00, None, None),
    ("Paid Search", "Bing Ads (Microsoft Advertising)", "Brand Search - Defensive", "Exact - Brand Terms", 5200, 0.098, "cpc", 0.85, 0.092, 0.00, None, None),
    ("Paid Search", "Bing Ads (Microsoft Advertising)", "Non-Brand Search - Category", "Phrase - Marketing Analytics", 11000, 0.029, "cpc", 2.70, 0.041, 0.00, None, None),
    # ---------------- Paid Social -----------------
    ("Paid Social", "Facebook", "Lead Gen - Demo Requests", "Lookalike 1% - Customers", 95000, 0.0115, "cpm", 9.5, 0.022, 0.18, None, None),
    ("Paid Social", "Facebook", "Lead Gen - Demo Requests", "Interest - Marketing Ops", 80000, 0.0098, "cpm", 8.2, 0.017, 0.15, None, None),
    ("Paid Social", "Facebook", "Black Friday / Cyber Week", "Retargeting - Engaged 90d", 120000, 0.0140, "cpm", 10.5, 0.035, 0.22, None, None),
    ("Paid Social", "Facebook", "Customer Stories Video", "Reels - Broad Audience", 110000, 0.0062, "cpm", 6.5, 0.008, 0.38, None, None),
    ("Paid Social", "LinkedIn Ads", "ABM - Enterprise Accounts", "Matched Audiences - Tier 1", 30000, 0.0058, "cpm", 38.0, 0.060, 0.00, date(2023, 1, 9), None),
    ("Paid Social", "LinkedIn Ads", "ABM - Enterprise Accounts", "Job Title - VP Marketing", 36000, 0.0049, "cpm", 33.0, 0.048, 0.00, date(2023, 1, 9), None),
    ("Paid Social", "LinkedIn Ads", "Webinar Series - Data Strategy", "Sponsored Content - Event Promo", 24000, 0.0071, "cpm", 29.0, 0.090, 0.00, date(2023, 1, 9), None),
    ("Paid Social", "LinkedIn Ads", "Insights 2.0 Product Launch", "Video Ads - Launch Teaser", 40000, 0.0044, "cpm", 27.0, 0.030, 0.27, date(2023, 4, 3), date(2023, 5, 31)),
    # ---------------- Organic ---------------------
    ("Organic", "Google Search Console", "Organic - Blog & Resources", "Blog Articles", 52000, 0.021, "free", 0, 0.018, 0.00, None, None),
    ("Organic", "Google Search Console", "Organic - Blog & Resources", "Product Pages", 21000, 0.046, "free", 0, 0.052, 0.00, None, None),
    ("Organic", "Organic Social (LinkedIn Page)", "Organic - Social Posts", "Company Page Posts", 14000, 0.0125, "free", 0, 0.010, 0.09, None, None),
]

SEASON = {1: 0.86, 2: 0.90, 3: 1.00, 4: 1.02, 5: 1.04, 6: 0.94, 7: 0.84, 8: 0.86, 9: 1.03, 10: 1.08, 11: 1.22, 12: 1.06}
WEEKDAY = [1.06, 1.10, 1.09, 1.05, 0.97, 0.80, 0.78]  # Mon..Sun (B2B pattern)


def noise(sd):
    return math.exp(random.gauss(0, sd) - sd * sd / 2)


def in_black_friday(d):
    return date(d.year, 11, 15) <= d <= date(d.year, 12, 2)


def build_rows():
    rows = []
    d = START
    while d <= END:
        t = (d - START).days / 365.0  # years since start
        for (ch, src, camp, aset, base, ctr, model, cost, cvr, vvr, a_from, a_to) in AD_SETS:
            if a_from and d < a_from or a_to and d > a_to:
                continue
            bf = in_black_friday(d)
            if camp == "Black Friday / Cyber Week" and not bf:
                continue
            if camp == "Webinar Series - Data Strategy" and d.month in (7, 8, 12):
                continue  # no webinars in summer / December

            vol = base * SEASON[d.month] * WEEKDAY[d.weekday()]
            c_ctr, c_cost, c_cvr = ctr, cost, cvr

            # year-over-year growth, different per channel
            growth = {"Programmatic": 0.10, "Paid Search": 0.22, "Paid Social": 0.15, "Organic": 0.38}[ch]
            vol *= 1 + growth * t
            if src == "StackAdapt":  # onboarded Mar-2022, ramps over ~6 months
                vol *= min(1.0, 0.25 + (d - date(2022, 3, 1)).days / 180)
            if ch == "Programmatic" and d.year == 2023 and d.month in (7, 8, 9):
                vol *= 0.62  # budget trimmed in Q3 ...
            if ch == "Paid Search" and d.year == 2023 and d.month in (7, 8, 9):
                vol *= 1.25  # ... and moved into search
            if bf and ch != "Organic":
                vol *= 1.35
                c_cost *= 1.18  # auction pressure: CPM/CPC up during BFCM
                c_cvr *= 1.20
            if camp == "Insights 2.0 Product Launch":
                c_cvr *= 1.15
            if src == "Facebook" and d.year == 2023:
                if 6 <= d.month <= 8:  # creative fatigue
                    c_ctr *= 1 - 0.12 * (d.month - 5)
                elif d.month == 9:
                    c_ctr *= 1.12  # creative refresh
            if ch == "Organic" and d.year == 2023 and d.month >= 3:
                c_ctr *= 1.08  # better titles / snippets
            if src == "Google Search Ads 360" and d.year == 2023:
                c_cost *= 1.07  # CPC inflation YoY

            imp = int(vol * noise(0.18))
            clk = int(round(imp * c_ctr * noise(0.12)))
            if model == "cpm":
                spend = imp / 1000 * c_cost * noise(0.06)
            elif model == "cpc":
                spend = clk * c_cost * noise(0.08)
            else:
                spend = 0.0
            conv = int(round(clk * c_cvr * noise(0.25)))
            vv = int(imp * vvr * noise(0.10)) if vvr else 0
            rows.append([d.isoformat(), ch, src, camp, aset, imp, clk, round(spend, 2), conv, vv])
        d += timedelta(days=1)
    return rows


def main():
    rows = build_rows()
    header = ["date", "channel", "data_source", "campaign", "ad_set",
              "impressions", "clicks", "spend", "conversions", "video_views"]
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "marketing_daily.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

    # compact payload for the HTML: dimension dictionaries + integer-indexed rows
    dims = {k: [] for k in ("channel", "source", "campaign", "adset")}
    idx = {k: {} for k in dims}

    def code(k, v):
        if v not in idx[k]:
            idx[k][v] = len(dims[k])
            dims[k].append(v)
        return idx[k][v]

    day0 = START
    compact = []
    for r in rows:
        dd = (date.fromisoformat(r[0]) - day0).days
        compact.append([dd, code("channel", r[1]), code("source", r[2]), code("campaign", r[3]),
                        code("adset", r[4]), r[5], r[6], r[7], r[8], r[9]])
    payload = {"start": day0.isoformat(), "dims": dims, "rows": compact}
    tpl = (ROOT / "dashboard_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*__DATA__*/null", json.dumps(payload, separators=(",", ":")))
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    print(f"rows={len(rows)}  html_kb={len(html)//1024}")


if __name__ == "__main__":
    main()
