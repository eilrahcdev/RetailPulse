"""Data-free first-load layouts; reruns mask the real DOM in loading.js."""

from html import escape

import streamlit as st

from src.data_processing import SALE, RETURN, EXCLUDED

from src.layout import (
    EVIDENCE_HEIGHT, EXPLORER_COLUMNS, EXPLORER_HEIGHT, FILTER_COLUMNS,
    KPI_COLUMNS, PAGINATION_COLUMNS, QUALITY_LABELS, RANKING_COLUMNS,
    ROW_HEIGHT, SALES_LABELS, TREND_HEIGHT, country_chart_height, product_chart_height,
    AUTO_TABLE_HEIGHT, BAR_DRILLDOWN_HINT, TREND_DRILLDOWN_HINT, PRODUCT_SCOPE_HINT,
    AUDIT_SCOPE_HINT, QUALITY_COUNT_HINT, OVERVIEW_RANKING_HEIGHT, OVERVIEW_PRODUCT_NOTE, OVERVIEW_RECORDS_HINT,
)


def text(width=80, role="caption", lines=1, complete=False):
    bars = "".join(f'<span style="width:{width if i == 0 else 58}%"></span>' for i in range(lines))
    marker = ' data-rp-skeleton-complete="true"' if complete else ""
    st.html(f'<div class="rp-skeleton-copy rp-skeleton-{role}" aria-hidden="true"{marker}>{bars}</div>')


def control(label, width=70):
    st.html(
        f'<div class="rp-skeleton-field" aria-hidden="true"><div>{escape(label)}</div>'
        f'<div class="rp-skeleton-input"><span style="width:{width}%"></span></div></div>'
    )


def measured_text(measure, role="caption"):
    st.html(f'<div class="rp-skeleton-measured rp-skeleton-{role}" aria-hidden="true">'
            f'<span>{escape(measure)}</span></div>')


def action(label, primary=False, tertiary=False):
    modifier = " rp-skeleton-action-primary" if primary else " rp-skeleton-action-tertiary" if tertiary else ""
    st.html(f'<div class="rp-skeleton-action{modifier}" aria-hidden="true">{escape(label)}</div>')


def segments(label, options, compact=False):
    key = "product_ranking_skeleton" if label == "Rank products by" else "revenue_aggregation_skeleton"
    st.segmented_control(label, options, default=options[0], required=True, disabled=True, key=key,
                         label_visibility="collapsed" if compact else "visible", width="content" if compact else "stretch")


def disclosure(label):
    st.html(f'<div class="rp-skeleton-disclosure" aria-hidden="true">{escape(label)}</div>')


def chart(height):
    st.html(f'<div class="rp-skeleton-chart" style="height:{height}px" aria-hidden="true"></div>')


def table(height, columns=5, row_height=ROW_HEIGHT):
    cells = "".join('<span></span>' for _ in range(columns))
    rows = "".join(f'<div>{cells}</div>' for _ in range(max(1, (height - ROW_HEIGHT) // row_height)))
    st.html(
        f'<div class="rp-skeleton-table" aria-hidden="true" style="height:{height}px;'
        f'--rp-skeleton-columns:{columns};--rp-skeleton-row:{row_height}px">'
        f'<div class="rp-skeleton-table-head">{cells}</div>{rows}</div>'
    )


def kpis(quality=False, overview=False):
    with st.container(key="kpi_grid_skeleton"):
        for column, label in zip(st.columns(KPI_COLUMNS), QUALITY_LABELS if quality else SALES_LABELS):
            column.metric(label, " ", delta=None if quality else "…", delta_color="off",
                          help=None if quality else "Metric definition is loading.")
    if overview:
        return
    if quality:
        st.caption("A row may trigger several checks. Findings do not automatically invalidate a sale or remove a source record.")
    else:
        measured_text("Positive-sales KPIs · Compared with DD MMM YYYY - DD MMM YYYY · Credits reported separately · Zero baselines have no percentage")


def rankings(full=False, country=False):
    name = "countries" if country else "products"
    if not full:
        with st.container(border=True, key=f"panel_{name}_skeleton"):
            with st.container(key=f"ranking_header_skeleton_{name}", horizontal=True, vertical_alignment="center", gap="small"):
                st.subheader("Top 5 countries" if country else "Top 5 invoice items")
                if country:
                    st.caption("Revenue · GBP", width="content")
                else:
                    segments("Rank products by", ["Revenue", "Units"], compact=True)
            chart(OVERVIEW_RANKING_HEIGHT)
            row = ('<div class="rp-rank-row"><div class="rp-skeleton-copy"><span></span></div>'
                   '<div class="rp-skeleton-copy"><span></span></div>'
                   '<div class="rp-skeleton-copy" style="width:96px"><span></span></div></div>')
            st.html(f'<div class="rp-rank-list" aria-hidden="true">{row * 5}</div>')
            with st.container(key=f"ranking_note_skeleton_{name}"):
                measured_text("Country: 00.0% of selected revenue.") if country else st.caption(OVERVIEW_PRODUCT_NOTE)
            with st.container(key=f"ranking_footer_skeleton_{name}", horizontal=True, vertical_alignment="top", gap="small"):
                disclosure("View country data" if country else "View product data")
                action("View geographic analysis" if country else "View product performance", tertiary=True)
        return
    with st.container(border=True, key=f"panel_{name}_skeleton"):
        st.header(("Revenue by Country" if full else "Top 5 countries") if country else "Top 10 Best-Selling Products" if full else "Top 5 invoice items")
        if not country:
            segments("Rank products by", ["Revenue", "Units"])
        chart(country_chart_height(15 if full else 5) if country else product_chart_height(10 if full else 5))
        st.caption(BAR_DRILLDOWN_HINT)
        if country:
            measured_text("Country contributes 00.0% of selected revenue. Top countries shown.")
        else:
            st.caption(PRODUCT_SCOPE_HINT)
        if not full:
            disclosure("View country data" if country else "View product data")
            action("View geographic analysis" if country else "View product performance")
    if full:
        text(90)
        disclosure("Record drilldown options")
        st.header("Country performance detail" if country else "Product performance detail")
        if not country:
            text(68)
        table(AUTO_TABLE_HEIGHT, columns=5)
        action("Download country performance" if country else "Download product performance")


def overview():
    kpis(overview=True)
    with st.container(key="overview_summary_skeleton", horizontal=True, vertical_alignment="center", gap="small"):
        measured_text("Positive sales · Compared with DD MMM YYYY - DD MMM YYYY · Credits separate")
        action("View sales analysis", tertiary=True)
    with st.container(key="overview_charts_skeleton"):
        left, right = st.columns(RANKING_COLUMNS, gap="medium")
        with left:
            rankings()
        with right:
            rankings(country=True)
    st.caption(OVERVIEW_RECORDS_HINT)
    with st.container(key="panel_credit_summary_skeleton"):
        with st.container(key="credit_summary_row_skeleton", horizontal=True, vertical_alignment="center", gap="small"):
            text(74, "body")
            action("Inspect recorded credits", tertiary=True)
        st.caption("Reported separately from positive sales. Credits may relate to sales outside the selected dates.")
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        text(70)
        action("Review excluded lines", tertiary=True)


def sales_analysis():
    with st.container(border=True, key="panel_trend_skeleton"):
        st.header("Sales trends")
        with st.container(key="trend_controls_skeleton"):
            left, right = st.columns(2)
            with left:
                control("Sales metric")
            with right:
                segments("Group sales by", ["Daily", "Weekly"])
        st.subheader(f"{st.session_state.get('sales_metric', 'Revenue')} over time")
        chart(TREND_HEIGHT)
        st.caption(TREND_DRILLDOWN_HINT)
        st.caption("Positive sales · Currency: GBP · Weeks start Monday · Edge buckets include selected dates only")
        st.caption("Select dates across multiple months to enable monthly grouping.")
    st.header("Period comparison")
    text(80)
    table(36 * 5 + 3, row_height=36)
    text(94)
    action("Download period comparison")
    disclosure("View breakdown & records")
    with st.container(border=True, key="panel_returns_skeleton"):
        st.header("Returns & cancellations")
        for column, label in zip(st.columns(3), ["Recorded credit value", "Credit invoices", "Observed sales less credits"]):
            column.metric(label, " ")
        text(95, lines=3)
        control("Credit composition / Countries / Items / Monthly credits")
        table(ROW_HEIGHT * 5 + 3)
        text(92, lines=2)


def explorer():
    with st.container(border=True, key="panel_explorer_skeleton"):
        st.header("Transaction records")
        left, right = st.columns(EXPLORER_COLUMNS)
        with left:
            control("Search transactions")
        with right:
            st.multiselect("Transaction types", [SALE, RETURN, EXCLUDED], default=[SALE, RETURN, EXCLUDED],
                           disabled=True, key="transaction_types_skeleton")
        measured_text("Matching transactions · DD MMM YYYY - DD MMM YYYY")
        size, page, _ = st.columns(PAGINATION_COLUMNS)
        with size:
            control("Rows per page")
        with page:
            control("Page")
        measured_text("Page of pages. Download includes every matching row, beyond the current page.")
        table(EXPLORER_HEIGHT, columns=7)
        action("Download filtered transactions")


def quality():
    kpis(quality=True)
    with st.container(border=True, key="panel_quality_checks_skeleton"):
        st.header("Quality checks")
        table(AUTO_TABLE_HEIGHT)
        st.caption(QUALITY_COUNT_HINT)
    with st.container(border=True, key="panel_quality_impact_skeleton"):
        st.header("Business interpretation")
        left, right = st.columns(2)
        for column, label in zip([left, right], ["Sales without customer attribution", "Sales value on exact repeated rows"]):
            with column:
                st.metric(label, " ")
                text(94, lines=3)
        text(90)
    with st.container(border=True, key="panel_quality_validation_skeleton"):
        st.header("Metric validation")
        table(ROW_HEIGHT * 7 + 3)
        text(91, lines=2)
    with st.container(border=True, key="panel_quality_evidence_skeleton"):
        st.header("Source evidence")
        left, right = st.columns(EXPLORER_COLUMNS)
        with left:
            control("Quality check")
        with right:
            control("Search source evidence")
        text(70)
        control("Evidence page", 30)
        table(EVIDENCE_HEIGHT, columns=7)
        text(95, lines=2)
        action("Download quality evidence")


def workbook_skeleton(page, source_name="Online Retail.xlsx"):
    with st.container(key="workbook_loading"):
        measured_text("Historical dataset · Data through DD MMM YYYY · GBP", "metadata")
        if page == "Data Quality Center":
            st.radio("Audit scope", ["Entire workbook", "Current filters"], horizontal=True,
                     disabled=True, key="quality_scope_skeleton")
            st.caption(AUDIT_SCOPE_HINT)
        with st.container(key="filters_skeleton"):
            for column, label in zip(st.columns(FILTER_COLUMNS, gap="small", vertical_alignment="bottom"),
                                     ["Date range", "Country", "Product", "Reset filters"]):
                with column:
                    action(label) if label == "Reset filters" else control(label)
        if page != "Data Quality Center":
            measured_text("00,000 invoice lines · Exact repeats retained")
        if page == "Overview":
            overview()
        elif page == "Sales Analysis":
            sales_analysis()
        elif page == "Data Explorer":
            explorer()
        elif page == "Data Quality Center":
            quality()
        else:
            kpis()
            rankings(full=True, country=page == "Geographic Analysis")
        disclosure("Data quality & metric definitions")
        text(85, complete=True)
