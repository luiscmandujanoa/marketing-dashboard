# Marketing dashboard in Data Studio

An online store pays for ads in several places and needs to know which campaigns bring sales.
This dashboard puts **spend, clicks, orders and revenue on one page**, by week, channel and campaign.

**Tools:** Data Studio (called Looker Studio until April 2026), Google Sheets, Python (to create the data)

> **All the data is fictional.** I invented the store, Tailwood Pets, its campaigns and every number for this project. The channel names are real, but the results are not and say nothing about how those platforms perform.

**[Open the live dashboard](https://datastudio.google.com/reporting/c9d97707-f4ef-4ac5-a624-d7760d2221e2)** and try the channel and date filters.

[![Marketing dashboard](images/01_dashboard.png)](https://datastudio.google.com/reporting/c9d97707-f4ef-4ac5-a624-d7760d2221e2)

## Questions it answers

| Question | Where to look |
|---|---|
| How much did we spend and sell? Is it better than before? | Six main numbers, compared with the previous 13 weeks |
| Do sales grow when we spend more? | Revenue and spend by week |
| Which channels reach the target? | ROAS by channel, with a line at 3 |
| Which campaigns need attention? | Campaign table, with ROAS under 3 in red |

ROAS is revenue divided by spend. A ROAS of 3 means $3 of revenue for each $1 spent on ads.

## What the sample data shows

From April 6 to July 5, 2026, compared with the previous 13 weeks:

- **Spend grew faster than revenue.** Spend went up 24.5% and revenue 17.2%, so ROAS went down from 3.35 to 3.15.
- **TikTok Ads used 21% of the spend and brought 8% of the revenue.** Its ROAS was 1.20, and its spend doubled.
- **Best Sellers had the most revenue:** $37,247 with a ROAS of 4.30.
- **Five of the ten campaigns were under the target of 3.**

With real data, my first step would be to stop the increase in TikTok spend and review its two campaigns.

## Data

One table with one row per day and campaign: 1,666 rows, from January 5 to July 5, 2026.

| Column | Meaning |
|---|---|
| Date | Day |
| Channel | Google Search, Google Shopping, Meta Ads or TikTok Ads |
| Campaign | Ten campaigns. Spring Sale ran only from April 20 to May 17 |
| Impressions | Times the ads were shown |
| Clicks | Clicks on the ads |
| Spend | Cost of the ads, in US dollars |
| Orders | Orders that came from the ads |
| Revenue | Value of those orders, in US dollars |

## Calculated fields

| Field | Formula |
|---|---|
| ROAS | `SUM(Revenue) / SUM(Spend)` |
| Cost per order | `SUM(Spend) / SUM(Orders)` |
| CTR | `SUM(Clicks) / SUM(Impressions)` |

## Main decisions

- **Ratios are calculated from the totals.** An average of daily ROAS values would give a small day the same weight as a big one.
- **The two periods have the same length.** Each one has 13 full weeks, from Monday to Sunday, so the comparison is fair.
- **More spend is not green or red.** It is only good if the sales grow too.
- **The totals can be checked.** The `check` sheet in the Excel file calculates the main numbers with formulas, to compare them with the dashboard.

## Use the data

Upload `data/marketing_data.xlsx` to Google Drive, open it with Google Sheets and connect the `marketing_data` sheet to Data Studio.

To create the data again (optional, it gives the same numbers):

```powershell
python -m pip install -r requirements.txt
python python/create_data.py
```

## Files

- `data/marketing_data.xlsx` has the data and the `check` sheet, ready for Google Sheets.
- `data/marketing_data.csv` has the same data as text.
- `python/create_data.py` creates the data.

## Limits

- The target of 3 is an example. A real target depends on the profit margin of the store.
- Each order belongs to one campaign. In real life a customer can see several ads before buying.
