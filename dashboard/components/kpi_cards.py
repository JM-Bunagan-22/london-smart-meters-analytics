"""KPI value formatting for the top summary row."""

from src import aggregations as agg


def compute_kpis(daily_df):
    if daily_df.empty:
        return "—", "—", "—", "—"

    households = agg.total_households(daily_df)
    avg_daily = agg.avg_daily_consumption(daily_df)
    date_min, date_max = agg.date_range(daily_df)
    holiday_gap = agg.holiday_vs_regular_gap_pct(daily_df)

    households_str = f"{households:,}"
    avg_daily_str = f"{avg_daily:.2f}" if avg_daily == avg_daily else "—"
    date_range_str = (
        f"{date_min.strftime('%b %Y')} – {date_max.strftime('%b %Y')}"
        if date_min is not None and date_max is not None
        else "—"
    )
    holiday_gap_str = f"{holiday_gap:+.1f}%" if holiday_gap == holiday_gap else "—"

    return households_str, avg_daily_str, date_range_str, holiday_gap_str
