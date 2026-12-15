# Dummy Data Generation Approach

**File:** `data/marketing_daily.csv` holds 13,519 rows, one per day per ad set, from Jan 1, 2022 to Dec 31, 2023. `generate_data.py` produces it. The script uses only the Python standard library and a fixed seed, so it is fully reproducible.

**Grain and columns:**

- Dimensions: `date`, `channel`, `data_source`, `campaign`, `ad_set`
- Metrics: `impressions`, `clicks`, `spend`, `conversions`, `video_views`

The file stores only additive metrics. CTR, CPM, CPC and conversion rate are calculated in the BI layer, so they re-aggregate correctly at any level (channel, source, campaign, day or month). That mirrors how a normalized MCDM-style table would feed a dashboard.

## Hierarchy

| Channel | Data sources | Example campaigns |
|---|---|---|
| Programmatic | Amazon Ad Server (Sizmek), StackAdapt, Google DV360 | Always-On Brand Awareness, Customer Stories Video, Site Retargeting |
| Paid Search | Google Search Ads 360, Bing Ads (Microsoft Advertising) | Brand Defensive, Non-Brand Category, Competitor Conquest |
| Paid Social | Facebook, LinkedIn Ads | Lead Gen – Demo Requests, ABM – Enterprise Accounts, Webinar Series |
| Organic | Google Search Console, Organic Social (LinkedIn Page) | Blog & Resources, Social Posts |

There are 25 ad sets across 13 campaigns.

## How each number is built

Each ad set has realistic benchmark parameters for its channel:

| Parameter | Programmatic | Search | Paid social | Organic |
|---|---|---|---|---|
| Base daily volume | CTR 0.1–0.6% | CTR 3–11% | Facebook CTR ~1% | — |
| Cost | CPM $7–24 | CPC $0.85–6.80 | Facebook CPM ~$9; LinkedIn CPM $27–38 | $0 spend |
| Conversion rate | low | — | LinkedIn: high (B2B) | — |
| Video view rate | CTV/YouTube/Reels only | — | — | — |

The daily value is then built as:

```
impressions = base × month seasonality × weekday (B2B: weekends −20%) × YoY growth × events × log-normal noise
clicks      = impressions × CTR × noise
spend       = CPM × impressions/1000 (display/social)  or  CPC × clicks (search)
conversions = clicks × CVR × noise
```

The log-normal noise keeps every value positive and gives the spiky daily sparklines the original design shows.

## Story deliberately baked in, so the dashboard has something to find

1. **Q4 seasonality:** Black Friday / Cyber Week (Nov 15 – Dec 2) brings +35% volume, CPC/CPM inflation of +18% and a higher CVR.
2. **Insights 2.0 product launch:** a burst flight across DV360, Search and LinkedIn in Apr–May 2023.
3. **Facebook creative fatigue:** CTR decays from about 0.90% in May to 0.58% in August, then recovers to 1.02% after a September creative refresh.
4. **LinkedIn ABM launched in Jan 2023:** it has no 2022 baseline, so its % Δ is blank ("-"), just as in the original screenshot.
5. **Q3 budget reallocation:** Programmatic spend drops about 40% in Jul–Sep and Paid Search absorbs it.
6. **Organic SEO program:** organic grows +31% YoY in impressions and its CTR improves (+6.8%).
7. **Search CPC inflation:** Google CPCs rise 7% YoY, which erodes efficiency.

## A deliberate deviation from the screenshot

The screenshot's numbers are internally inconsistent: $36M spend on 89K impressions implies a $405K CPM, and a 10% CTR on display is unrealistic. I kept the **layout** identical but used **benchmark-realistic values**:

- $13.7M of 2023 spend
- 565M impressions
- 1.08% blended CTR
- $24 CPM
- $2.24 CPC

That keeps every derived ratio coherent when you slice the data.
