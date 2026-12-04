"""Plotly figures with a shared visual language and real aggregated values."""

from html import escape
from textwrap import wrap

import pandas as pd
import plotly.graph_objects as go

from src.layout import TREND_HEIGHT, OVERVIEW_RANKING_HEIGHT, product_chart_height, country_chart_height
from src.utils import money
from src.metrics import aligned_sales_series, sales_series


ACCENT = "#2759FB"
INK = "#070C27"
MUTED = "#56617B"
COMPARISON = "#717B94"
GRID = "#E8ECF5"
FONT = "Arial, Helvetica, sans-serif"


def finish(figure: go.Figure, height: int = 300, money_axis: bool = True) -> go.Figure:
    figure.update_layout(
        height=height,
        margin=dict(l=8, r=24, t=40, b=16),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=INK, size=12),
        hoverlabel=dict(bgcolor="white", bordercolor="#DCE2F0", font_color=INK, font_size=13),
        legend=dict(orientation="h", y=1.12, x=0, font_size=12),
        hovermode="x unified",
        dragmode=False,
    )
    figure.update_xaxes(showgrid=False, zeroline=False, automargin=True, tickfont_color=MUTED, nticks=6)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, tickfont_color=MUTED, nticks=5)
    if money_axis:
        figure.update_yaxes(tickprefix="£", tickformat="~s")
    return figure


def revenue_chart(frame, start, end, aggregation="Daily", previous=None):
    return sales_trend_chart(frame, start, end, aggregation, previous, "Revenue")


def sales_trend_chart(frame, start, end, aggregation="Daily", previous=None, measure="Revenue", *, current_series=None, previous_series=None):
    current = sales_series(frame, start, end, aggregation) if current_series is None else current_series
    figure = go.Figure()
    money_axis = measure in {"Revenue", "AOV"}
    value_format = "£%{y:,.2f}" if money_axis else "%{y:,.0f}"

    if previous is not None:
        prior = aligned_sales_series(previous, start, end, aggregation) if previous_series is None else previous_series
        figure.add_trace(go.Scatter(
            x=prior["Period"], y=prior[measure], name="Previous period (aligned)",
            mode="lines+markers" if len(prior) < 3 else "lines",
            line=dict(color=COMPARISON, width=1.8, dash="dash"),
            marker=dict(size=8, symbol="diamond"),
            hovertemplate="Previous: " + value_format + "<extra></extra>",
        ))
    figure.add_trace(go.Scatter(
        x=current["Period"], y=current[measure], name="Selected period",
        mode="lines+markers",
        line=dict(color=ACCENT, width=2.6), marker=dict(size=8 if len(current) < 3 else 4, symbol="circle"),
        hovertemplate="Selected: " + value_format + "<extra></extra>",
    ))
    figure = finish(figure, height=TREND_HEIGHT, money_axis=money_axis)
    figure.update_xaxes(tickformat="%d %b" if aggregation != "Monthly" else "%b %Y")
    figure.update_yaxes(rangemode="tozero")
    if len(current) < 3:
        figure.update_xaxes(tickmode="array", tickvals=current["Period"])
    return figure


def products_chart(products: pd.DataFrame, ranking: str = "Revenue", limit: int = 10, overview=False):
    chosen = products.sort_values(ranking, ascending=False, kind="stable").head(limit).iloc[::-1].copy()
    chosen["Label"] = [
        escape(description if len(description) <= 25 else description[:24] + "…") + "<br>" + escape(code)
        for description, code in zip(chosen["Description"], chosen["StockCode"])
    ]
    if overview:
        chosen["Label"] = [
            "<br>".join(escape(line) for line in wrap(str(description), 28)[:2])
            + ("…" if len(wrap(str(description), 28)) > 2 else "")
            for description in chosen["Description"]
        ]
    currency = "£" if ranking == "Revenue" else ""
    figure = go.Figure(go.Bar(
        x=chosen[ranking], y=chosen["StockCode"], orientation="h",
        marker_color=[ACCENT if index == len(chosen) - 1 else COMPARISON for index in range(len(chosen))],
        texttemplate=f"{currency}%{{x:,.0f}}", textposition="outside", cliponaxis=False,
        customdata=chosen[["Description", "StockCode"]].to_numpy(),
        hovertemplate=f"%{{customdata[0]}}<br>Code: %{{customdata[1]}}<br>{ranking}: {currency}%{{x:,.2f}}<extra></extra>",
    ))
    figure = finish(figure, height=product_chart_height(len(chosen)), money_axis=False)
    figure.update_layout(hovermode="closest", showlegend=False, bargap=0.4, margin=dict(t=12, r=72))
    figure.update_xaxes(showgrid=True, gridcolor=GRID, tickprefix=currency, tickformat="~s")
    figure.update_yaxes(
        type="category", categoryorder="array", categoryarray=chosen["StockCode"],
        showgrid=False, tickmode="array", tickvals=chosen["StockCode"], ticktext=chosen["Label"], nticks=None,
    )
    if overview:
        figure.update_layout(height=OVERVIEW_RANKING_HEIGHT)
        figure.update_yaxes(ticklabelstandoff=8)
    return figure


def countries_chart(countries: pd.DataFrame, limit: int = 8, overview=False):
    chosen = countries.head(limit).iloc[::-1]
    figure = go.Figure(go.Bar(
        x=chosen["Revenue"], y=chosen["Country"], orientation="h",
        marker_color=[ACCENT if index == len(chosen) - 1 else COMPARISON for index in range(len(chosen))],
        texttemplate="£%{x:.3s}", textposition="outside", cliponaxis=False,
        customdata=chosen[["Share", "Orders"]].to_numpy(),
        hovertemplate="%{y}<br>Revenue: £%{x:,.2f}<br>Share: %{customdata[0]:.1f}%<br>Orders: %{customdata[1]:,.0f}<extra></extra>",
    ))
    figure = finish(figure, height=country_chart_height(len(chosen)), money_axis=False)
    figure.update_layout(hovermode="closest", showlegend=False, bargap=0.4, margin=dict(t=12, r=72))
    figure.update_xaxes(showgrid=True, gridcolor=GRID, tickprefix="£", tickformat="~s")
    figure.update_yaxes(type="category", categoryorder="array", categoryarray=chosen["Country"], showgrid=False, dtick=1, nticks=None)
    if overview:
        figure.update_layout(height=OVERVIEW_RANKING_HEIGHT, margin=dict(r=136))
        figure.update_yaxes(ticklabelstandoff=8)
        figure.update_traces(texttemplate="", textposition="none")
        figure.update_xaxes(rangemode="tozero")
        for row in chosen.itertuples():
            figure.add_annotation(
                x=1, xref="paper", xshift=124, xanchor="right", y=row.Country, yref="y",
                text=f"{money(row.Revenue, compact=True)} · {row.Share:.1f}%",
                showarrow=False, font=dict(size=12, color=INK),
            )
    return figure


def performance_chart(monthly: pd.DataFrame, measure: str):
    money_axis = measure in ["Revenue", "AOV"]
    hover = "%{x|%b %Y}<br>" + ("£" if money_axis else "") + "%{y:,.2f}<extra></extra>"
    figure = go.Figure(go.Bar(
        x=monthly["Period"], y=monthly[measure],
        marker_color=ACCENT, hovertemplate=hover,
    ))
    figure = finish(figure, height=280, money_axis=money_axis)
    step = max(1, (len(monthly) + 5) // 6)
    figure.update_xaxes(tickmode="array", tickvals=monthly["Period"].iloc[::step], tickformat="%b %Y")
    return figure
