"""UI behavior tests use fixtures only; they do not claim real-dataset totals."""

from pathlib import Path
from unittest.mock import patch

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def local_workbook_metadata(tmp_path, monkeypatch):
    """Mocked workbook reads must also work without an on-disk UCI download."""
    dataset_path = Path(__file__).resolve().parents[1] / "data/raw/Online Retail.xlsx"
    placeholder = tmp_path / "workbook-metadata"
    placeholder.touch()
    metadata = placeholder.stat()
    original_exists = Path.exists
    original_stat = Path.stat

    def exists(path):
        return True if path == dataset_path else original_exists(path)

    def stat(path, *args, **kwargs):
        return metadata if path == dataset_path else original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "exists", exists)
    monkeypatch.setattr(Path, "stat", stat)


@pytest.fixture
def app(raw_transactions):
    st.cache_data.clear()
    with patch("src.data_processing.read_workbook", return_value=raw_transactions):
        application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
        application.run(timeout=30)
        yield application
    st.cache_data.clear()


def test_all_five_navigation_destinations_render(app):
    for page in ["Overview", "Sales Analysis", "Product Performance", "Geographic Analysis", "Data Explorer"]:
        app.radio(key="navigation").set_value(page).run(timeout=30)
        assert not app.exception
        assert app.title[0].value == ("Sales Overview" if page == "Overview" else page)


def test_country_product_filters_and_empty_state(app):
    assert not app.exception
    app.multiselect(key="countries").set_value(["France"]).run()
    assert not app.exception
    assert app.metric[0].value == "£12.00"
    assert app.metric[1].value == "1"
    app.multiselect(key="products").set_value(["B"]).run()
    assert not app.exception
    assert any("No transactions match" in message.value for message in app.info)


def test_duplicate_toggle_and_reset_filters(app):
    assert app.metric[0].value == "£57.00"
    app.toggle(key="exclude_duplicates").set_value(True).run()
    assert app.metric[0].value == "£37.00"
    app.multiselect(key="countries").set_value(["France"]).run()
    next(button for button in app.button if button.label == "Reset filters").click().run()
    assert not app.exception
    assert app.multiselect(key="countries").value == []
    assert app.metric[0].value == "£37.00"
    app.toggle(key="exclude_duplicates").set_value(False).run()
    assert app.multiselect(key="countries").value == []
    assert app.multiselect(key="products").value == []
    assert app.metric[0].value == "£57.00"


def test_explorer_search_updates_visible_rows(app):
    app.radio(key="navigation").set_value("Data Explorer").run()
    next(widget for widget in app.text_input if widget.label == "Search transactions").set_value("plate").run()
    assert not app.exception
    table = next(table.value for table in app.dataframe if "InvoiceNo" in table.value.columns)
    assert len(table) == 2
    assert table.StockCode.eq("B").all()


def test_explorer_transaction_type_selection(app):
    from src.data_processing import RETURN

    app.radio(key="navigation").set_value("Data Explorer").run()
    app.multiselect(key="transaction_types").set_value([RETURN]).run()
    assert not app.exception
    table = next(table.value for table in app.dataframe if "InvoiceNo" in table.value.columns)
    assert len(table) == 2
    assert table.TransactionType.eq(RETURN).all()
    app.multiselect(key="transaction_types").set_value([]).run()
    assert any("No transactions match this search" in message.value for message in app.info)


def test_empty_workbook_shows_actionable_state(raw_transactions):
    st.cache_data.clear()
    with patch("src.data_processing.read_workbook", return_value=raw_transactions.iloc[:0]):
        application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
    assert not application.exception
    assert any("no dated transactions" in message.value for message in application.warning)
    st.cache_data.clear()


def test_unreadable_workbook_shows_error():
    st.cache_data.clear()
    with patch("src.data_processing.read_workbook", side_effect=ValueError("Missing required columns: InvoiceNo")):
        application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
    assert not application.exception
    assert any("could not be loaded" in message.value for message in application.error)
    st.cache_data.clear()


def test_missing_local_workbook_shows_download_and_upload_guidance():
    original_exists = Path.exists
    dataset_path = Path(__file__).resolve().parents[1] / "data/raw/Online Retail.xlsx"

    def exists_without_dataset(path):
        return False if path == dataset_path else original_exists(path)

    with patch.object(Path, "exists", exists_without_dataset):
        application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
    assert not application.exception
    assert any("Add the Online Retail workbook" in message.value for message in application.info)


def test_date_selection_and_uncovered_comparison(app):
    from datetime import date

    app.date_input(key="date_range").set_value((date(2011, 1, 2), date(2011, 1, 2))).run()
    assert not app.exception
    assert app.metric[0].value == "£12.00"
    assert app.metric[1].value == "1"
    app.date_input(key="date_range").set_value((date(2011, 1, 1), date(2011, 1, 1))).run()
    assert not app.exception
    assert all(metric.delta == "" for metric in app.metric)
    assert any("Comparison unavailable" in caption.value for caption in app.caption)


def test_quality_center_preserves_existing_navigation_and_source_scope(app):
    app.radio(key="navigation").set_value("Data Quality Center").run()
    assert not app.exception
    assert app.title[0].value == "Data Quality Center"
    assert app.metric[0].value == "7"
    assert app.metric[1].value == "4"
    assert app.date_input(key="date_range").disabled
    assert app.multiselect(key="countries").disabled
    checks = next(table.value for table in app.dataframe if "Validation" in table.value.columns)
    assert checks.Result.eq("PASS").all()
    app.radio(key="navigation").set_value("Overview").run()
    assert app.metric[0].value == "£57.00"
    assert not app.date_input(key="date_range").disabled


def test_quality_current_scope_respects_dates_and_keeps_audit_evidence(app):
    from datetime import date

    app.radio(key="navigation").set_value("Data Quality Center").run()
    app.radio(key="quality_scope").set_value("Current filters").run()
    app.date_input(key="date_range").set_value((date(2011, 1, 2), date(2011, 1, 2))).run()
    assert not app.exception
    assert app.metric[0].value == "1"
    assert app.metric[1].value == "1"
    app.selectbox(key="quality_check").set_value("missing_customer").run()
    evidence = next(table.value for table in app.dataframe if "QualityIssues" in table.value.columns)
    assert len(evidence) == 1
    assert evidence.SourceRow.iloc[0] == 5


def test_quality_center_can_inspect_an_entirely_undated_workbook(raw_transactions):
    raw_transactions["InvoiceDate"] = "invalid-date"
    st.cache_data.clear()
    with patch("src.data_processing.read_workbook", return_value=raw_transactions):
        application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
        application.radio(key="navigation").set_value("Data Quality Center").run()
    assert not application.exception
    assert application.metric[0].value == "7"
    evidence = next(table.value for table in application.dataframe if "QualityIssues" in table.value.columns)
    assert len(evidence) == 7
    assert evidence.InvoiceDate.eq("invalid-date").all()
    st.cache_data.clear()


def test_keyboard_product_drilldown_and_back_restore_global_filters(app):
    app.selectbox(key="record_picker_products_chart").set_value("A").run()
    app.button(key="inspect_picker_products_chart").click().run()
    assert not app.exception
    assert app.title[0].value == "Data Explorer"
    assert app.multiselect(key="products").value == ["A"]
    assert app.multiselect(key="transaction_types").value == ["Sale"]
    rows = next(table.value for table in app.dataframe if "InvoiceNo" in table.value.columns)
    assert len(rows) == 3
    assert rows.StockCode.eq("A").all()
    assert rows.TransactionType.eq("Sale").all()
    app.button(key="drilldown_back").click().run()
    assert not app.exception
    assert app.title[0].value == "Sales Overview"
    assert app.multiselect(key="products").value == []
    assert app.metric[0].value == "£57.00"


def test_returns_composition_is_observed_and_reconciles_in_ui(app):
    app.radio(key="navigation").set_value("Sales Analysis").run()
    assert not app.exception
    composition = next(table.value for table in app.dataframe if "UsableCreditValue" in table.value.columns)
    assert composition.UsableCreditValue.sum() == 20
    assert composition.Lines.sum() == 2


def test_zero_sales_bucket_keeps_a_path_back_to_the_chart(app):
    import pandas as pd

    app.radio(key="navigation").set_value("Sales Analysis").run()
    app.selectbox(key="record_picker_revenue_chart").set_value(pd.Timestamp("2011-01-04")).run()
    app.button(key="inspect_picker_revenue_chart").click().run()
    assert not app.exception
    assert app.title[0].value == "Data Explorer"
    assert any("No transactions match this search" in message.value for message in app.info)
    app.button(key="drilldown_back").click().run()
    assert not app.exception
    assert app.title[0].value == "Sales Analysis"
    table = next(table.value for table in app.dataframe if "Selected period" in table.value.columns)
    assert table["Selected period"].iloc[0] == 57


def test_aggregation_is_initialized_after_quality_page_and_filter_reset(app):
    app.radio(key="navigation").set_value("Sales Analysis").run()
    app.segmented_control(key="revenue_aggregation").set_value("Weekly").run()
    app.radio(key="navigation").set_value("Data Quality Center").run()
    app.radio(key="navigation").set_value("Sales Analysis").run()
    next(button for button in app.button if button.label == "Reset filters").click().run()
    assert not app.exception
    assert app.segmented_control(key="revenue_aggregation").value in {"Daily", "Weekly", "Monthly"}
    table = next(table.value for table in app.dataframe if "Selected period" in table.value.columns)
    assert table["Selected period"].iloc[0] == 57


def test_overview_and_analysis_have_distinct_content_and_navigation(app):
    assert len(app.metric) == 4
    assert not any(header.value == "Performance summary" for header in app.header)
    assert sum("Compared with" in caption.value or "Comparison unavailable" in caption.value for caption in app.caption) == 1
    assert not any(header.value == "Sales trends" for header in app.header)
    app.multiselect(key="countries").set_value(["France"]).run()
    app.button(key="view_sales_analysis").click().run()
    assert not app.exception
    assert app.title[0].value == "Sales Analysis"
    assert app.multiselect(key="countries").value == ["France"]
    assert {metric.label for metric in app.metric}.isdisjoint({"Total Revenue", "Total Orders", "Units Sold", "Average Order Value"})
    assert any(header.value == "Sales trends" for header in app.header)
    assert not any(header.value.startswith("Monthly ") for header in app.header)
    assert "Monthly" not in app.segmented_control(key="revenue_aggregation").options
    for metric in ["Orders", "Average order value", "Units sold", "Revenue"]:
        app.selectbox(key="sales_metric").set_value(metric).run()
        assert not app.exception
    app.radio(key="navigation").set_value("Overview").run()
    assert app.metric[0].value == "£12.00"


@pytest.mark.parametrize("page", [
    "Overview", "Sales Analysis", "Product Performance", "Geographic Analysis",
    "Data Explorer", "Data Quality Center",
])
def test_first_load_removes_skeleton_content(page, raw_transactions):
    st.cache_data.clear()
    application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
    application.session_state["navigation"] = page
    with patch("src.data_processing.read_workbook", return_value=raw_transactions):
        application.run(timeout=30)
    assert not application.exception
    assert all(metric.value.strip() for metric in application.metric)
    assert all('class="rp-skeleton-' not in element.proto.body for element in application.get("html"))
    headers = [header.value for header in application.header]
    assert len(headers) == len(set(headers))
    st.cache_data.clear()


def test_loading_failure_removes_placeholders_and_recovers(raw_transactions):
    st.cache_data.clear()
    application = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
    with patch("src.data_processing.read_workbook", side_effect=ValueError("Invalid workbook")):
        application.run(timeout=30)
    assert not application.exception
    assert any("could not be loaded" in error.value for error in application.error)
    assert not application.metric
    assert all('class="rp-skeleton-' not in element.proto.body for element in application.get("html"))
    with patch("src.data_processing.read_workbook", return_value=raw_transactions):
        application.run(timeout=30)
    assert not application.exception
    assert application.metric[0].value == "£57.00"
    st.cache_data.clear()


def test_summary_links_keep_product_and_duplicate_filters(app):
    app.multiselect(key="products").set_value(["A"]).run()
    app.toggle(key="exclude_duplicates").set_value(True).run()
    app.button(key="view_products").click().run()
    assert not app.exception
    assert app.title[0].value == "Product Performance"
    assert app.multiselect(key="products").value == ["A"]
    assert app.toggle(key="exclude_duplicates").value
    app.radio(key="navigation").set_value("Overview").run()
    app.button(key="view_countries").click().run()
    assert app.title[0].value == "Geographic Analysis"
    assert app.multiselect(key="products").value == ["A"]


def test_selected_metric_and_grouping_survive_record_drilldown(app):
    import pandas as pd

    app.radio(key="navigation").set_value("Sales Analysis").run()
    app.selectbox(key="sales_metric").set_value("Average order value").run()
    app.segmented_control(key="revenue_aggregation").set_value("Weekly").run()
    app.selectbox(key="record_picker_revenue_chart").set_value(pd.Timestamp("2010-12-27")).run()
    app.button(key="inspect_picker_revenue_chart").click().run()
    assert not app.exception
    assert app.title[0].value == "Data Explorer"
    app.button(key="drilldown_back").click().run()
    assert not app.exception
    assert app.selectbox(key="sales_metric").value == "Average order value"
    assert app.segmented_control(key="revenue_aggregation").value == "Weekly"


def test_credit_details_action_preserves_scope_and_requests_section_focus(app):
    app.multiselect(key="countries").set_value(["United Kingdom"]).run()
    app.multiselect(key="products").set_value(["A"]).run()
    app.toggle(key="exclude_duplicates").set_value(True).run()
    dates = app.date_input(key="date_range").value
    app.button(key="view_credits").click().run()
    assert not app.exception
    assert app.title[0].value == "Sales Analysis"
    assert app.date_input(key="date_range").value == dates
    assert app.multiselect(key="countries").value == ["United Kingdom"]
    assert app.multiselect(key="products").value == ["A"]
    assert app.toggle(key="exclude_duplicates").value
    assert any("scrollIntoView" in element.proto.body for element in app.get("html"))
    assert next(metric.value for metric in app.metric if metric.label == "Recorded credit value") == "£10.00"


def test_excluded_action_opens_only_matching_review_lines(app):
    app.multiselect(key="countries").set_value(["United Kingdom"]).run()
    app.multiselect(key="products").set_value(["A"]).run()
    app.toggle(key="exclude_duplicates").set_value(True).run()
    dates = app.date_input(key="date_range").value
    app.button(key="view_excluded").click().run()
    assert not app.exception
    assert app.title[0].value == "Data Explorer"
    assert app.date_input(key="date_range").value == dates
    assert app.multiselect(key="countries").value == ["United Kingdom"]
    assert app.multiselect(key="products").value == ["A"]
    assert app.toggle(key="exclude_duplicates").value
    assert app.multiselect(key="transaction_types").value == ["Excluded / review"]
    rows = next(table.value for table in app.dataframe if "InvoiceNo" in table.value.columns)
    assert len(rows) == 1
    assert rows.InvoiceNo.eq("400").all()
    assert rows.UnitPrice.eq(0).all()


def test_credit_focus_does_not_survive_an_empty_selection(app):
    app.session_state["focus_credits"] = {"source": app.session_state["source_id"]}
    app.multiselect(key="countries").set_value(["France"]).run()
    app.multiselect(key="products").set_value(["B"]).run()
    assert any("No transactions match these filters" in message.value for message in app.info)
    assert "focus_credits" not in app.session_state
    app.multiselect(key="products").set_value([]).run()
    app.radio(key="navigation").set_value("Sales Analysis").run()
    assert not app.exception
    assert not any("scrollIntoView" in element.proto.body for element in app.get("html"))


def test_monthly_grouping_resets_when_date_range_becomes_one_month(app, raw_transactions):
    from datetime import date

    raw_transactions.loc[0, "InvoiceDate"] = "2010-12-31 09:00"
    st.cache_data.clear()
    app.run()
    app.radio(key="navigation").set_value("Sales Analysis").run()
    app.date_input(key="date_range").set_value((date(2010, 12, 31), date(2011, 1, 4))).run()
    app.segmented_control(key="revenue_aggregation").set_value("Monthly").run()
    assert not app.exception
    app.date_input(key="date_range").set_value((date(2011, 1, 1), date(2011, 1, 4))).run()
    assert not app.exception
    assert app.segmented_control(key="revenue_aggregation").value == "Daily"


def test_credit_only_selection_keeps_comparison_and_credits(app):
    from datetime import date

    app.radio(key="navigation").set_value("Sales Analysis").run()
    app.date_input(key="date_range").set_value((date(2011, 1, 3), date(2011, 1, 3))).run()
    assert not app.exception
    assert any("no valid positive sales" in message.value for message in app.info)
    comparison = next(table.value for table in app.dataframe if "Selected period" in table.value.columns)
    assert comparison["Selected period"].eq(0).all()
    assert app.metric[0].value == "£20.00"


@pytest.mark.parametrize("page,label,exporter", [
    ("Data Explorer", "Download filtered transactions", "src.views.transactions_csv"),
    ("Data Quality Center", "Download quality evidence", "src.quality_views.dataframe_csv"),
])
def test_large_exports_are_deferred_and_keep_their_row_scope(app, page, label, exporter):
    from importlib import import_module
    from io import BytesIO

    import pandas as pd

    module_name, function_name = exporter.rsplit(".", 1)
    original = getattr(import_module(module_name), function_name)
    with patch(exporter, wraps=original) as generate, patch("streamlit.download_button", wraps=st.download_button) as downloads:
        app.radio(key="navigation").set_value(page).run()
        assert not app.exception
        assert generate.call_count == 0
        request = next(call for call in downloads.call_args_list if call.args[0] == label)
        assert callable(request.args[1])
        expected = next(table.value for table in app.dataframe if "SourceRow" in table.value.columns)
        snapshot = request.args[1]
        exported = pd.read_csv(BytesIO(snapshot()))
        assert exported.SourceRow.tolist() == expected.SourceRow.tolist()
        if page == "Data Explorer":
            app.multiselect(key="countries").set_value(["France"]).run()
            assert not app.exception
            assert generate.call_count == 1
            # The pending download keeps its original population after a new filter render.
            pd.testing.assert_frame_equal(exported, pd.read_csv(BytesIO(snapshot())))
