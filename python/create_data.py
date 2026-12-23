"""Creates the fictional marketing data for the Data Studio dashboard.

The store (Tailwood Pets), the campaigns and all the numbers are invented.
Output: data/marketing_data.csv and data/marketing_data.xlsx (for Google Sheets)

Run it from the project folder:  python python/create_data.py
"""
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
START, MIDDLE, END = date(2026, 1, 5), date(2026, 4, 6), date(2026, 7, 5)
SALE_START, SALE_END = date(2026, 4, 20), date(2026, 5, 17)

# spend_1 and spend_2: average spend per day in the first and last 13 weeks
# cpc: cost per click, ctr: clicks / impressions
# cvr: orders / clicks, aov: average order value
CAMPAIGNS = [
    # channel, campaign, spend_1, spend_2, cpc, ctr, cvr, aov
    ("Google Search", "Brand Search", 30, 34, 0.48, 0.160, 0.068, 54),
    ("Google Search", "Dog Food Search", 85, 95, 1.10, 0.045, 0.063, 62),
    ("Google Search", "Cat Food Search", 70, 70, 1.05, 0.042, 0.054, 56),
    ("Google Shopping", "Best Sellers", 75, 95, 0.62, 0.012, 0.048, 55),
    ("Google Shopping", "All Products", 60, 60, 0.58, 0.009, 0.028, 50),
    ("Meta Ads", "New Customers", 110, 105, 0.85, 0.014, 0.036, 54),
    ("Meta Ads", "Retargeting", 40, 42, 0.70, 0.020, 0.070, 56),
    ("Meta Ads", "Spring Sale", 0, 90, 0.60, 0.018, 0.043, 50),
    ("TikTok Ads", "Puppy Videos", 40, 85, 0.42, 0.009, 0.011, 44),
    ("TikTok Ads", "Creator Ads", 30, 60, 0.50, 0.010, 0.016, 46),
]
# Monday to Sunday: people buy more at the weekend
WEEKDAY = [0.96, 0.94, 0.95, 0.98, 1.01, 1.08, 1.08]


def create_rows():
    rng = np.random.default_rng(2026)
    rows = []
    for day in pd.date_range(START, END):
        for channel, campaign, s1, s2, cpc, ctr, cvr, aov in CAMPAIGNS:
            if campaign == "Spring Sale" and not SALE_START <= day.date() <= SALE_END:
                continue
            base = s1 if day.date() < MIDDLE else s2
            spend = base * WEEKDAY[day.weekday()] * rng.normal(1, 0.08)
            clicks = max(1, round(spend / (cpc * rng.normal(1, 0.06))))
            impressions = round(clicks / (ctr * rng.normal(1, 0.07)))
            orders = rng.binomial(clicks, cvr)
            revenue = rng.gamma(6, aov / 6, orders).sum()
            rows.append((day, channel, campaign, impressions, clicks,
                         round(spend, 2), orders, round(revenue, 2)))
    return pd.DataFrame(rows, columns=["Date", "Channel", "Campaign", "Impressions",
                                       "Clicks", "Spend", "Orders", "Revenue"])


def check(df):
    assert not df.duplicated(["Date", "Campaign"]).any()
    assert not df.isna().any().any()
    assert (df["Impressions"] >= df["Clicks"]).all()
    assert (df["Clicks"] >= df["Orders"]).all()
    assert (df["Spend"] > 0).all()
    assert ((df["Orders"] == 0) == (df["Revenue"] == 0)).all()


def write_excel(df, path):
    with pd.ExcelWriter(path, engine="xlsxwriter", datetime_format="yyyy-mm-dd") as writer:
        df.to_excel(writer, sheet_name="marketing_data", index=False)
        book = writer.book
        head = book.add_format({"bold": True, "bg_color": "#1F2937", "font_color": "white"})
        bold = book.add_format({"bold": True})
        day = book.add_format({"num_format": "yyyy-mm-dd", "align": "left"})
        whole = book.add_format({"num_format": "#,##0"})
        money = book.add_format({"num_format": "$#,##0.00"})
        ratio = book.add_format({"num_format": "0.00"})

        ws = writer.sheets["marketing_data"]
        for i, name in enumerate(df.columns):
            ws.write(0, i, name, head)
        ws.set_column("A:A", 12)
        ws.set_column("B:C", 18)
        ws.set_column("D:E", 12, whole)
        ws.set_column("F:F", 12, money)
        ws.set_column("G:G", 12, whole)
        ws.set_column("H:H", 12, money)
        ws.freeze_panes(1, 0)

        # Totals to compare with the dashboard
        ws = book.add_worksheet("check")
        ws.set_column("A:A", 24)
        ws.set_column("B:C", 18)
        ws.write(0, 0, "Compare these totals with the dashboard. All data is fictional.", bold)
        for i, name in enumerate(["", "Last 13 weeks", "Previous 13 weeks"]):
            ws.write(2, i, name, head)
        ws.write(3, 0, "From")
        ws.write(4, 0, "To")
        periods = [(MIDDLE, END), (START, date(2026, 4, 5))]
        for col, (first, last) in enumerate(periods, start=1):
            letter = "ABC"[col]
            part = df[df["Date"].between(pd.Timestamp(first), pd.Timestamp(last))]
            ws.write_datetime(3, col, pd.Timestamp(first), day)
            ws.write_datetime(4, col, pd.Timestamp(last), day)
            total = {}
            for row, (name, source, fmt) in enumerate(
                    [("Spend", "F", money), ("Revenue", "H", money),
                     ("Clicks", "E", whole), ("Orders", "G", whole)], start=5):
                total[name] = part[name].sum()
                ws.write(row, 0, name)
                ws.write_formula(row, col,
                    f"=SUMIFS(marketing_data!{source}:{source},marketing_data!A:A,\">=\"&{letter}4,"
                    f"marketing_data!A:A,\"<=\"&{letter}5)", fmt, total[name])
            ws.write(9, 0, "ROAS (revenue / spend)")
            ws.write_formula(9, col, f"={letter}7/{letter}6", ratio, total["Revenue"] / total["Spend"])
            ws.write(10, 0, "Cost per order")
            ws.write_formula(10, col, f"={letter}6/{letter}9", money, total["Spend"] / total["Orders"])


if __name__ == "__main__":
    data = create_rows()
    check(data)
    DATA.mkdir(exist_ok=True)
    data.to_csv(DATA / "marketing_data.csv", index=False, date_format="%Y-%m-%d")
    write_excel(data, DATA / "marketing_data.xlsx")
    print(f"{len(data):,} rows created")
