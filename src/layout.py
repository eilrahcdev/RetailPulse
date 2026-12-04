"""Dimensions shared by analytical views and their loading placeholders."""

KPI_COLUMNS = [1.4, 1, 1, 1]
FILTER_COLUMNS = [1.25, 1, 1.4, 0.65]
RANKING_COLUMNS = [1.4, 1]
EXPLORER_COLUMNS = [1, 1.4]
PAGINATION_COLUMNS = [1, 1, 2]
ROW_HEIGHT = 32
EXPLORER_HEIGHT = 440
EVIDENCE_HEIGHT = 400
TREND_HEIGHT = 340
OVERVIEW_RANKING_HEIGHT = 300
AUTO_TABLE_HEIGHT = 400

BAR_DRILLDOWN_HINT = "Select one bar, then inspect its matching positive-sales records."
TREND_DRILLDOWN_HINT = "Select one current-period point on the solid line, then inspect its records."
PRODUCT_SCOPE_HINT = "Positive invoice items include postage and charges. Ranked by stock code; descriptions are labels."
OVERVIEW_PRODUCT_NOTE = "Includes postage and other positive invoice charges."
OVERVIEW_RECORDS_HINT = "Select a bar or open a data section to inspect matching sales records."
AUDIT_SCOPE_HINT = "Source auditing runs before duplicate exclusions. Entire workbook includes undated rows; Current filters includes only matching dated source rows."
QUALITY_COUNT_HINT = "Each percentage uses all source rows in the chosen scope. Counts overlap and must not be added to estimate affected rows."

SALES_LABELS = ("Total Revenue", "Total Orders", "Average Order Value", "Units Sold")
QUALITY_LABELS = ("Source rows", "Rows with findings", "Excluded / review rows", "Exact repeats")


def product_chart_height(count):
    return max(300, count * 34 + 32)


def country_chart_height(count):
    return max(310, count * 30 + 30)
