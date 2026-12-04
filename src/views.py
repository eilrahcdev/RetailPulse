"""Streamlit presentation; all analytical calculations live in metrics.py."""

import math
from functools import partial
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from src import charts
from src.layout import (
    KPI_COLUMNS, RANKING_COLUMNS, EXPLORER_COLUMNS, PAGINATION_COLUMNS,
    ROW_HEIGHT, EXPLORER_HEIGHT, SALES_LABELS, PRODUCT_SCOPE_HINT, OVERVIEW_PRODUCT_NOTE, OVERVIEW_RECORDS_HINT,
)
from src.drilldown_views import chart_selection, keyboard_picker, clear_drilldown
from src.returns_analysis import credit_composition, credits_by, monthly_credits
from src.data_processing import EXCLUDED, REQUIRED_COLUMNS, RETURN, SALE, dataframe_csv, search_transactions, transactions_csv
from src.metrics import (
    aligned_sales_series, change_percent, country_summary, period_comparison, previous_period,
    product_summary, return_summary, sales_metrics, sales_series,
)
from src.utils import date_label, money, number


PLOT_CONFIG = {"displayModeBar": False, "responsive": True, "scrollZoom": False}


def show_chart(figure, key, description, kind=None, aggregation="Daily", show_hint=True):
    if kind:
        figure.update_layout(clickmode="event+select")
        event = st.plotly_chart(
            figure, width="stretch", theme=None, key=key, config=PLOT_CONFIG, alt=description,
            on_select="rerun", selection_mode="points",
        )
        chart_selection(figure, kind, event, key, aggregation, show_hint=show_hint)
    else:
        st.plotly_chart(figure, width="stretch", theme=None, key=key, config=PLOT_CONFIG, alt=description)


def kpi_cards(selected, previous, start, end, previous_label, show_caption=True):
    metrics = sales_metrics(selected)
    prior = sales_metrics(previous) if previous is not None else None
    entries = [
        (SALES_LABELS[0], metrics.revenue, money(metrics.revenue), "Gross positive-sales revenue in GBP."),
        (SALES_LABELS[1], metrics.orders, number(metrics.orders), "Distinct invoices with at least one valid positive-sales line."),
        (SALES_LABELS[2], metrics.average_order_value, money(metrics.average_order_value), "Selected positive-sales revenue divided by distinct selected sales invoices."),
        (SALES_LABELS[3], metrics.units, number(metrics.units), "Sum of quantity on valid positive-sales lines."),
    ]
    prior_values = [prior.revenue, prior.orders, prior.average_order_value, prior.units] if prior else [None] * 4
    with st.container(key="kpi_grid"):
        for index, column in enumerate(st.columns(KPI_COLUMNS)):
            label, value, formatted, definition = entries[index]
            change = change_percent(value, prior_values[index]) if prior else None
            delta = f"{change:+.1f}%" if change is not None else None
            if prior is None:
                help_text = definition + " A full previous equivalent period is outside dataset coverage."
            elif change is None:
                help_text = definition + " No positive sales in the previous period; percentage change is undefined."
            else:
                help_text = definition + " Compared with " + previous_label + "."
            with column:
                st.metric(
                    label, formatted, delta=delta, border=False, help=help_text,
                )
    if not show_caption:
        return
    if prior is None:
        st.caption("KPIs use positive sales; credits are separate. Comparison unavailable: the full preceding period is outside coverage.")
    else:
        st.caption(f"Positive-sales KPIs · Compared with {previous_label} · Credits reported separately · Zero baselines have no percentage")


def trend_panel(selected, previous, start, end):
    with st.container(border=True, key="panel_trend"):
        st.header("Sales trends")
        with st.container(key="trend_controls"):
            metric_column, grouping_column = st.columns([1, 1])
            metric = metric_column.selectbox(
                "Sales metric", ["Revenue", "Orders", "Average order value", "Units sold"], key="sales_metric",
            )
            measure = {"Revenue": "Revenue", "Orders": "Orders", "Average order value": "AOV", "Units sold": "Units"}[metric]
            options = ["Daily", "Weekly"]
            days = (pd.Timestamp(end) - pd.Timestamp(start)).days + 1
            if pd.Timestamp(start).to_period("M") != pd.Timestamp(end).to_period("M"):
                options.append("Monthly")
            default = "Monthly" if days > 62 else "Weekly" if days > 31 else "Daily"
            if st.session_state.get("revenue_aggregation") not in options:
                st.session_state["revenue_aggregation"] = default
            aggregation = grouping_column.segmented_control(
                "Group sales by", options, required=True, key="revenue_aggregation",
            )
        st.subheader(f"{metric} over time")
        current_series = sales_series(selected, start, end, aggregation)
        previous_series = aligned_sales_series(previous, start, end, aggregation) if previous is not None else None
        figure = charts.sales_trend_chart(selected, start, end, aggregation, previous, measure,
                                          current_series=current_series, previous_series=previous_series)
        show_chart(
            figure,
            "revenue_chart", f"{metric} on positive sales, with the previous period aligned when available.",
            kind="revenue", aggregation=aggregation,
        )
        st.caption("Positive sales · Currency: GBP · Weeks start Monday · Edge buckets include selected dates only")
        if measure == "AOV":
            st.caption("Average order value is revenue divided by distinct invoices in each bucket. Gaps mean no sales orders.")
        if len(options) == 2:
            st.caption("Select dates across multiple months to enable monthly grouping.")
    return figure, aggregation, measure, current_series, previous_series


def products_panel(selected, full=False):
    products = product_summary(selected)
    limit = 10 if full else 5
    with st.container(border=True, key="panel_products"):
        st.header("Top 10 Best-Selling Products" if full else "Top 5 invoice items")
        ranking = st.segmented_control(
            "Rank products by", ["Revenue", "Units"], default="Revenue", required=True, key="product_ranking",
        )
        if products.empty:
            st.info("No positive-sales products match these filters.")
        else:
            figure = charts.products_chart(products, ranking, limit=limit)
            show_chart(figure, "products_chart", f"Top {limit} invoice items ranked by {ranking.lower()}.", kind="product")
        st.caption(PRODUCT_SCOPE_HINT)
        if not full and not products.empty:
            with st.expander("View product data"):
                st.dataframe(
                    products.sort_values(ranking, ascending=False, kind="stable").head(limit),
                    hide_index=True, width="stretch", row_height=ROW_HEIGHT,
                    column_config={"Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f")},
                )
                keyboard_picker(figure, "product", "products_chart")
        if not full:
            st.button("View product performance", key="view_products", on_click=navigate_to, args=("Product Performance",))
    if full and not products.empty:
        with st.expander("Record drilldown options"):
            keyboard_picker(figure, "product", "products_chart")
        st.header("Product performance detail")
        st.caption(f"{len(products):,} products · First 100 shown · Full results available below")
        st.dataframe(
            products.head(100), hide_index=True, width="stretch", row_height=ROW_HEIGHT,
            column_config={
                "StockCode": st.column_config.TextColumn("Stock code", width=100),
                "Description": st.column_config.TextColumn("Item description", width=300),
                "Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f"),
                "Units": st.column_config.NumberColumn("Units sold", format="localized"),
                "Orders": st.column_config.NumberColumn("Orders", format="localized"),
            },
        )
        st.download_button("Download product performance", partial(dataframe_csv, products),
                           "retailpulse-products.csv", "text/csv", icon=":material/download:", on_click="ignore")


def country_panel(selected, full=False):
    countries = country_summary(selected)
    with st.container(border=True, key="panel_countries"):
        st.header("Revenue by Country" if full else "Top 5 countries")
        if countries.empty:
            st.info("No positive-sales countries match these filters.")
        else:
            figure = charts.countries_chart(countries, 15 if full else 5)
            show_chart(figure, "countries_chart", "Countries ranked by positive-sales revenue in GBP.", kind="country")
            top = countries.iloc[0]
            st.caption(f"{top.Country} contributes {top.Share:.1f}% of selected revenue. Top {min(len(countries), 15 if full else 5)} countries shown.")
            if not full:
                with st.expander("View country data"):
                    st.dataframe(
                        countries.head(5), hide_index=True, width="stretch", row_height=ROW_HEIGHT,
                        column_config={
                            "Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f"),
                            "Share": st.column_config.NumberColumn("Revenue share (%)", format="%.1f%%"),
                        },
                    )
                    keyboard_picker(figure, "country", "countries_chart")
        if not full:
            st.button("View geographic analysis", key="view_countries", on_click=navigate_to, args=("Geographic Analysis",))
    if full and not countries.empty:
        with st.expander("Record drilldown options"):
            keyboard_picker(figure, "country", "countries_chart")
        st.header("Country performance detail")
        st.dataframe(
            countries, hide_index=True, width="stretch", row_height=ROW_HEIGHT,
            column_config={
                "Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f"),
                "Orders": st.column_config.NumberColumn("Orders", format="localized"),
                "Units": st.column_config.NumberColumn("Units sold", format="localized"),
                "Share": st.column_config.NumberColumn("Revenue share (%)", format="%.1f%%"),
            },
        )
        st.download_button("Download country performance", partial(dataframe_csv, countries),
                           "retailpulse-countries.csv", "text/csv", icon=":material/download:", on_click="ignore")


def navigate_to(page):
    st.session_state["navigation"] = page


def overview_comparison(previous, start, end):
    with st.container(key="overview_summary", horizontal=True, vertical_alignment="center", gap="small"):
        comparison = (f"Compared with {date_label(*previous_period(start, end))}" if previous is not None
                      else "Comparison unavailable: preceding period outside coverage")
        st.caption(f"Positive sales · {comparison} · Credits separate")
        st.button("View sales analysis", type="tertiary", key="view_sales_analysis", on_click=navigate_to, args=("Sales Analysis",))


def ranking_rows(rows, kind, ranking):
    items = []
    for index, row in enumerate(rows.itertuples(), 1):
        label = str(row.Description if kind == "products" else row.Country)
        value = money(row.Revenue) if kind == "countries" or ranking == "Revenue" else number(row.Units)
        share = f'<small>{row.Share:.1f}% of revenue</small>' if kind == "countries" else ""
        code = f'<small class="rp-rank-code">Code {escape(str(row.StockCode))}</small>' if kind == "products" else ""
        items.append(
            f'<div class="rp-rank-row" role="listitem"><span class="rp-rank-index">{index}</span>'
            f'<span class="rp-rank-label">{escape(label)}{code}</span>'
            f'<span class="rp-rank-value"><strong>{escape(value)}</strong>{share}</span></div>'
        )
    label = "Top invoice items" if kind == "products" else "Top countries"
    st.html(f'<div class="rp-rank-list" role="list" aria-label="{label}">{"".join(items)}</div>')


def overview_ranking_panel(selected, kind):
    is_product = kind == "products"
    summary = product_summary(selected) if is_product else country_summary(selected)
    chart_key = "products_chart" if is_product else "countries_chart"
    with st.container(border=True, key=f"panel_{kind}"):
        with st.container(key=f"ranking_header_{kind}", horizontal=True, vertical_alignment="center", gap="small"):
            st.subheader("Top 5 invoice items" if is_product else "Top 5 countries")
            if is_product:
                ranking = st.segmented_control("Rank products by", ["Revenue", "Units"], default="Revenue",
                                               required=True, key="product_ranking", label_visibility="collapsed", width="content")
            else:
                ranking = "Revenue"
                st.caption("Revenue · GBP", width="content")
        if summary.empty:
            st.info("No positive-sales items match these filters." if is_product else "No positive-sales countries match these filters.")
            return
        rows = summary.sort_values(ranking, ascending=False, kind="stable").head(5)
        figure = (charts.products_chart(summary, ranking, limit=5, overview=True) if is_product
                  else charts.countries_chart(summary, 5, overview=True))
        show_chart(figure, chart_key, "Top five invoice items." if is_product else "Top five countries by revenue.",
                   kind="product" if is_product else "country", show_hint=False)
        ranking_rows(rows, kind, ranking)
        with st.container(key=f"ranking_note_{kind}"):
            st.caption(OVERVIEW_PRODUCT_NOTE if is_product else
                       f"{summary.iloc[0].Country}: {summary.iloc[0].Share:.1f}% of selected revenue.")
        with st.container(key=f"ranking_footer_{kind}", horizontal=True, vertical_alignment="top", gap="small"):
            with st.expander("View product data" if is_product else "View country data"):
                configs = {"Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f")}
                if not is_product:
                    configs["Share"] = st.column_config.NumberColumn("Revenue share (%)", format="%.1f%%")
                st.dataframe(rows, hide_index=True, width="stretch", row_height=ROW_HEIGHT, column_config=configs)
                keyboard_picker(figure, "product" if is_product else "country", chart_key)
            st.button("View product performance" if is_product else "View geographic analysis", type="tertiary",
                      key="view_products" if is_product else "view_countries", on_click=navigate_to,
                      args=("Product Performance" if is_product else "Geographic Analysis",))


def credit_focus_context():
    return {
        "source": st.session_state.get("source_id"), "dates": tuple(st.session_state.get("date_range", ())),
        "countries": tuple(st.session_state.get("countries", [])), "products": tuple(st.session_state.get("products", [])),
        "duplicates": st.session_state.get("exclude_duplicates", False),
    }


def inspect_credits():
    st.session_state["navigation"] = "Sales Analysis"
    st.session_state["focus_credits"] = credit_focus_context()


def inspect_excluded():
    clear_drilldown()
    st.session_state["navigation"] = "Data Explorer"
    st.session_state["transaction_types"] = [EXCLUDED]
    st.session_state["transaction_search"] = ""
    st.session_state["transaction_page"] = 1


def overview(selected, previous, start, end):
    overview_comparison(previous, start, end)
    with st.container(key="overview_charts"):
        left, right = st.columns(RANKING_COLUMNS, gap="medium")
        with left:
            overview_ranking_panel(selected, "products")
        with right:
            overview_ranking_panel(selected, "countries")
    st.caption(OVERVIEW_RECORDS_HINT)
    credits = return_summary(selected)
    with st.container(key="panel_credit_summary"):
        with st.container(key="credit_summary_row", horizontal=True, vertical_alignment="center", gap="small"):
            st.markdown(f"**Recorded credits: {money(credits['credit_value'])}** · {credits['credit_invoices']:,} credit invoices")
            st.button("Inspect recorded credits", type="tertiary", key="view_credits", on_click=inspect_credits)
        st.caption("Reported separately from positive sales. Credits may relate to sales outside the selected dates.")
    excluded = int(selected.TransactionType.eq(EXCLUDED).sum())
    if excluded:
        with st.container(key="excluded_summary", horizontal=True, vertical_alignment="center", gap="small"):
            st.caption(f"{excluded:,} selected lines are excluded from sales and usable credits.")
            st.button("Review excluded lines", type="tertiary", key="view_excluded", on_click=inspect_excluded)


def sales_analysis(selected, previous, start, end, focus_request=None):
    figure, aggregation, measure, current_series, previous_series = trend_panel(selected, previous, start, end)
    st.header("Period comparison")
    st.caption(f"Selected: {date_label(start, end)} · Previous: {date_label(*previous_period(start, end))}")
    comparison = period_comparison(selected, previous)
    st.dataframe(
        comparison, hide_index=True, width="stretch", row_height=36,
        column_config={
            "Selected period": st.column_config.NumberColumn(format="%,.2f"),
            "Previous period": st.column_config.NumberColumn(format="%,.2f"),
            "Change": st.column_config.NumberColumn("Absolute change", format="%+,.2f"),
            "Change (%)": st.column_config.NumberColumn(format="%+.1f%%"),
        },
    )
    st.caption("Positive sales only. Percentage changes are undefined for zero baselines; unavailable comparisons are blank.")
    if previous is None:
        st.info("Comparison unavailable: the complete preceding period is outside dataset coverage.")
    st.download_button("Download period comparison", partial(dataframe_csv, comparison), "retailpulse-period-comparison.csv", "text/csv", on_click="ignore", icon=":material/download:")
    with st.expander(f"View {aggregation.lower()} breakdown & records"):
        table = current_series.copy()
        if previous is not None:
            table["Previous metric (aligned)"] = previous_series[measure]
        st.caption("All rows follow the chart grouping. Partial buckets include selected dates only. Orders are distinct per bucket; they may not add to period orders if an invoice spans buckets.")
        st.caption("The previous series is shifted by the selection's number of days before grouping. Average order value is blank when a bucket has no orders.")
        st.dataframe(
            table, hide_index=True, width="stretch", row_height=ROW_HEIGHT,
            column_config={
                "Period": st.column_config.DateColumn("Bucket start", format="DD MMM YYYY"),
                "From": st.column_config.DateColumn("Selected from", format="DD MMM YYYY"),
                "To": st.column_config.DateColumn("Selected to", format="DD MMM YYYY"),
                "Revenue": st.column_config.NumberColumn("Revenue (GBP)", format="£%,.2f"),
                "AOV": st.column_config.NumberColumn("Average order value (GBP)", format="£%,.2f"),
                "Previous metric (aligned)": st.column_config.NumberColumn(
                    f"Previous {st.session_state['sales_metric'].lower()} (aligned)",
                    format="£%,.2f" if measure in {"Revenue", "AOV"} else "%,.0f",
                ),
            },
        )
        export = table.rename(columns={"Previous metric (aligned)": f"Previous {measure} (aligned)"})
        st.download_button("Download sales breakdown", partial(dataframe_csv, export), "retailpulse-sales-breakdown.csv", "text/csv", on_click="ignore", icon=":material/download:")
        keyboard_picker(figure, "revenue", "revenue_chart", aggregation)
    credits_panel(selected)
    if focus_request is not None and focus_request == credit_focus_context():
        script = (Path(__file__).resolve().parents[1] / "assets" / "focus-credits.js").read_text(encoding="utf-8")
        st.html(f"<script>{script}</script>", unsafe_allow_javascript=True)


def credits_panel(selected):
    credits = return_summary(selected)
    with st.container(border=True, key="panel_returns"):
        st.header("Returns & cancellations")
        columns = st.columns(3)
        columns[0].metric("Recorded credit value", money(credits["credit_value"]))
        columns[1].metric("Credit invoices", number(credits["credit_invoices"]))
        columns[2].metric("Observed sales less credits", money(credits["observed_net"]))
        st.caption(
            "Credits are valid negative-quantity lines at positive prices, including C-prefixed invoices. "
            "Observed sales less credits is a signed dataset subtotal, not reconciled accounting net revenue. "
            "A credit may refer to a sale outside the selected dates."
        )
        composition, countries, items, monthly_tab = st.tabs(["Credit composition", "Countries", "Items", "Monthly credits"])
        credit_columns = {
            "CreditValue": st.column_config.NumberColumn("Recorded credit value (GBP)", format="£%,.2f"),
            "UsableCreditValue": st.column_config.NumberColumn("Usable credit value (GBP)", format="£%,.2f"),
            "CreditUnits": st.column_config.NumberColumn("Credited units", format="localized"),
            "CreditInvoices": st.column_config.NumberColumn("Credit invoices", format="localized"),
            "Period": st.column_config.DateColumn("Month", format="MMM YYYY"),
        }
        with composition:
            st.dataframe(credit_composition(selected), hide_index=True, width="stretch", row_height=ROW_HEIGHT, column_config=credit_columns)
            st.caption("Review lines have no usable credit valuation. Categories describe recorded signs/prefixes, not return reasons or completed refunds.")
        with countries:
            st.dataframe(credits_by(selected, "Country"), hide_index=True, width="stretch", row_height=ROW_HEIGHT, column_config=credit_columns)
        with items:
            st.dataframe(credits_by(selected, "StockCode"), hide_index=True, width="stretch", row_height=ROW_HEIGHT, column_config=credit_columns)
        with monthly_tab:
            monthly_credit_table = monthly_credits(selected)
            st.dataframe(monthly_credit_table, hide_index=True, width="stretch", row_height=ROW_HEIGHT, column_config=credit_columns)
            st.caption("Only the selected dates contribute to each calendar month; edge months may be partial.")
            st.download_button("Download monthly credits", partial(dataframe_csv, monthly_credit_table), "retailpulse-monthly-credits.csv", "text/csv", icon=":material/download:", on_click="ignore")


def data_explorer(selected, start, end):
    with st.container(border=True, key="panel_explorer"):
        st.header("Transaction records")
        controls = st.columns(EXPLORER_COLUMNS)
        if "transaction_search" not in st.session_state:
            st.session_state["transaction_search"] = ""
        if "transaction_types" not in st.session_state:
            st.session_state["transaction_types"] = [SALE, RETURN, EXCLUDED]
        query = controls[0].text_input("Search transactions", value=None, key="transaction_search",
                                       placeholder="Invoice, stock code, description, customer or country") or ""
        types = controls[1].multiselect(
            "Transaction types", [SALE, RETURN, EXCLUDED], key="transaction_types",
        )
        shown = search_transactions(selected, query)
        shown = shown.loc[shown.TransactionType.isin(types)].sort_values("InvoiceDate", ascending=False, kind="stable")
        st.caption(f"{len(shown):,} matching transactions · {date_label(start, end)}")
        if shown.empty:
            st.info("No transactions match this search and transaction type selection. Clear the search or select another type.")
            return
        pagination = st.columns(PAGINATION_COLUMNS)
        size = pagination[0].selectbox("Rows per page", [25, 50, 100], index=1, key="rows_per_page")
        pages = max(1, math.ceil(len(shown) / size))
        if st.session_state.get("transaction_page", 1) > pages:
            st.session_state["transaction_page"] = 1
        page = pagination[1].number_input("Page", min_value=1, max_value=pages, step=1, key="transaction_page")
        st.caption(f"Page {page:,} of {pages:,}. Download includes every matching row, beyond the current page.")
        columns = REQUIRED_COLUMNS + ["Revenue", "TransactionType", "IsExactDuplicate", "ExclusionReason", "SourceRow"]
        st.dataframe(
            shown.iloc[(page - 1) * size:page * size][columns], hide_index=True, width="stretch",
            height=EXPLORER_HEIGHT, row_height=ROW_HEIGHT,
            column_order=[
                "InvoiceDate", "InvoiceNo", "Description", "Quantity", "UnitPrice", "Revenue",
                "Country", "TransactionType", "StockCode", "CustomerID", "IsExactDuplicate", "ExclusionReason", "SourceRow",
            ],
            column_config={
                "InvoiceDate": st.column_config.DatetimeColumn("Invoice date", format="DD MMM YYYY, HH:mm", width=160),
                "InvoiceNo": st.column_config.TextColumn("Invoice", width=100),
                "Description": st.column_config.TextColumn("Item description", width=240),
                "Quantity": st.column_config.NumberColumn("Quantity", format="localized", width=88),
                "Country": st.column_config.TextColumn("Country", width=120),
                "TransactionType": st.column_config.TextColumn("Record type", width=180),
                "StockCode": st.column_config.TextColumn("Stock code", width=100),
                "CustomerID": st.column_config.TextColumn("Customer", width=100),
                "ExclusionReason": st.column_config.TextColumn("Review reason", width=240),
                "UnitPrice": st.column_config.NumberColumn("Unit price (GBP)", format="£%,.2f"),
                "Revenue": st.column_config.NumberColumn("Line value (GBP)", format="£%,.2f"),
                "IsExactDuplicate": st.column_config.CheckboxColumn("Exact repeat"),
                "SourceRow": st.column_config.NumberColumn("Workbook row", format="%d"),
            },
        )
        st.download_button(
            "Download filtered transactions", partial(transactions_csv, shown),
            f"retailpulse-transactions-{start}-{end}.csv", "text/csv", icon=":material/download:", on_click="ignore",
        )


def methodology(report):
    with st.container(key="methodology"), st.expander("Data quality & metric definitions"):
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("**Source workbook quality**")
            st.caption("Counts describe the full loaded workbook before filters and duplicate policy.")
            st.dataframe(pd.DataFrame(report.items(), columns=["Check", "Rows"]), hide_index=True, width="stretch")
        with right:
            st.markdown("**How to read the numbers**")
            st.markdown(
                "- **Revenue:** Quantity × UnitPrice on valid, positive-quantity, positive-price sales lines. Prices are GBP.\n"
                "- **Orders:** unique sale invoice numbers, not transaction row counts. With a product filter, revenue and AOV cover only matching invoice lines.\n"
                "- **Credits:** valid negative quantities at positive prices. Positive-quantity cancellation invoices require review.\n"
                "- **Duplicates:** retained unless you enable the explicit exclusion option. Repeated lines can be legitimate.\n"
                "- **Missing values:** missing customers and descriptions do not remove valid sales. Invalid dates, identifiers, quantities, and prices exclude lines from KPIs.\n"
                "- **Comparisons:** the immediately preceding equal number of calendar days, using the same country/product/duplicate choices. Uncovered periods and zero baselines have no percentage.\n"
                "- **Scope:** positive charges and non-merchandise invoice lines remain if they meet the rules. Product categories, costs, margin, and verified return rates are not inferred."
            )
