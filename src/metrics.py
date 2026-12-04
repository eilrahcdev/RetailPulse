"""Small, testable business calculations shared by every dashboard page."""

from dataclasses import dataclass

import pandas as pd

from src.data_processing import RETURN, SALE


@dataclass(frozen=True)
class SalesMetrics:
    revenue: float
    orders: int
    average_order_value: float
    units: float


def sales_metrics(frame: pd.DataFrame) -> SalesMetrics:
    sales = frame.loc[frame["TransactionType"].eq(SALE), ["Revenue", "InvoiceNo", "Quantity"]]
    revenue = float(sales["Revenue"].sum())
    orders = int(sales["InvoiceNo"].nunique())
    return SalesMetrics(
        revenue=revenue,
        orders=orders,
        average_order_value=revenue / orders if orders else 0.0,
        units=float(sales["Quantity"].sum()),
    )


def change_percent(current: float, previous: float) -> float | None:
    return (current - previous) / previous * 100 if previous > 0 else None


def previous_period(start, end):
    """Use the same number of inclusive calendar days immediately before selection."""
    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    days = (end - start).days + 1
    previous_end = start - pd.Timedelta(days=1)
    return previous_end - pd.Timedelta(days=days - 1), previous_end


def comparison_is_available(frame: pd.DataFrame, start, end) -> bool:
    previous_start, previous_end = previous_period(start, end)
    dates = frame["InvoiceDate"].dropna()
    return bool(
        not dates.empty
        and previous_start >= dates.min().normalize()
        and previous_end <= dates.max().normalize()
    )


def daily_sales(frame: pd.DataFrame, start, end) -> pd.DataFrame:
    """Include zero-sales dates so charts do not connect across missing days."""
    sales = frame.loc[frame["TransactionType"].eq(SALE), ["InvoiceDate", "Revenue", "InvoiceNo", "Quantity"]].copy()
    sales["Date"] = sales["InvoiceDate"].dt.normalize()
    grouped = sales.groupby("Date").agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Units=("Quantity", "sum"),
    )
    index = pd.date_range(start, end, freq="D", name="Date")
    return grouped.reindex(index, fill_value=0).reset_index()


def period_summary(frame: pd.DataFrame, aggregation: str = "Monthly") -> pd.DataFrame:
    sales = frame.loc[frame["TransactionType"].eq(SALE), ["InvoiceDate", "Revenue", "InvoiceNo", "Quantity"]].copy()
    frequency = {"Daily": "D", "Weekly": "W-SUN", "Monthly": "M"}[aggregation]
    sales["Period"] = sales["InvoiceDate"].dt.to_period(frequency).dt.start_time
    grouped = sales.groupby("Period", as_index=False).agg(
        Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"), Units=("Quantity", "sum"),
    )
    grouped["AOV"] = grouped["Revenue"].div(grouped["Orders"].replace(0, float("nan"))).fillna(0)
    return grouped


def sales_series(frame: pd.DataFrame, start, end, aggregation: str = "Daily") -> pd.DataFrame:
    """Count distinct invoices within each bucket and include dates without sales."""
    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    frequency = {"Daily": "D", "Weekly": "W-SUN", "Monthly": "M"}[aggregation]
    dates = frame["InvoiceDate"]
    scoped = frame.loc[dates.ge(start) & dates.lt(end + pd.Timedelta(days=1)),
                       ["InvoiceDate", "TransactionType", "Revenue", "InvoiceNo", "Quantity"]]
    periods = pd.period_range(start, end, freq=frequency)
    series = period_summary(scoped, aggregation).set_index("Period")
    series = series.reindex(periods.start_time, fill_value=0).rename_axis("Period").reset_index()
    series["Orders"] = series["Orders"].astype(int)
    series["AOV"] = series["Revenue"].div(series["Orders"].replace(0, float("nan")))
    series["From"] = periods.start_time.where(periods.start_time >= start, start)
    series["To"] = periods.end_time.normalize().where(periods.end_time.normalize() <= end, end)
    series["Coverage"] = [
        "Full" if first == period.start_time and last == period.end_time.normalize() else "Partial"
        for period, first, last in zip(periods, series["From"], series["To"])
    ]
    return series


def aligned_sales_series(previous: pd.DataFrame, start, end, aggregation: str = "Daily") -> pd.DataFrame:
    """Align equal-length prior dates before grouping; never sum daily distinct counts."""
    prior_start, prior_end = previous_period(start, end)
    mask = previous["InvoiceDate"].ge(prior_start) & previous["InvoiceDate"].lt(prior_end + pd.Timedelta(days=1))
    shifted = previous.loc[mask, ["InvoiceDate", "TransactionType", "Revenue", "InvoiceNo", "Quantity"]].copy()
    shifted["InvoiceDate"] += pd.Timedelta(days=(pd.Timestamp(end) - pd.Timestamp(start)).days + 1)
    return sales_series(shifted, start, end, aggregation)


def period_comparison(selected: pd.DataFrame, previous: pd.DataFrame | None) -> pd.DataFrame:
    current = sales_metrics(selected)
    prior = sales_metrics(previous) if previous is not None else None
    rows = []
    for label, attribute in [
        ("Revenue (GBP)", "revenue"), ("Orders", "orders"),
        ("Average order value (GBP)", "average_order_value"), ("Units sold", "units"),
    ]:
        value = getattr(current, attribute)
        baseline = getattr(prior, attribute) if prior else None
        rows.append({
            "Metric": label, "Selected period": value, "Previous period": baseline,
            "Change": value - baseline if baseline is not None else None,
            "Change (%)": change_percent(value, baseline) if baseline is not None else None,
        })
    return pd.DataFrame(rows)


def product_summary(frame: pd.DataFrame) -> pd.DataFrame:
    sales = frame.loc[frame["TransactionType"].eq(SALE), ["StockCode", "Description", "Revenue", "Quantity", "InvoiceNo"]]
    grouped = sales.groupby("StockCode", as_index=False).agg(
        Description=("Description", "first"), Revenue=("Revenue", "sum"),
        Units=("Quantity", "sum"), Orders=("InvoiceNo", "nunique"),
    )
    return grouped.sort_values("Revenue", ascending=False, kind="stable").reset_index(drop=True)


def country_summary(frame: pd.DataFrame) -> pd.DataFrame:
    sales = frame.loc[frame["TransactionType"].eq(SALE), ["Country", "Revenue", "InvoiceNo", "Quantity"]]
    grouped = sales.groupby("Country", as_index=False).agg(
        Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"), Units=("Quantity", "sum"),
    )
    total = grouped["Revenue"].sum()
    grouped["Share"] = grouped["Revenue"] / total * 100 if total else 0.0
    return grouped.sort_values("Revenue", ascending=False, kind="stable").reset_index(drop=True)


def return_summary(frame: pd.DataFrame) -> dict[str, float | int]:
    returns = frame.loc[frame["TransactionType"].eq(RETURN), ["Revenue", "InvoiceNo", "Quantity"]]
    gross = sales_metrics(frame).revenue
    credits = float(-returns["Revenue"].sum())
    return {
        "credit_value": credits,
        "credit_invoices": int(returns["InvoiceNo"].nunique()),
        "credit_units": float(-returns["Quantity"].sum()),
        "observed_net": gross - credits,
    }
