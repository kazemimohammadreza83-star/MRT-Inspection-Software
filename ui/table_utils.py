
import streamlit as st
from datetime import date, datetime

from utils.jalali_calendar import jalali_date_picker


def normalize_date(value):
    """Convert supported date values to Python date objects."""

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip()[:10])
        except ValueError:
            return None

    return None


def render_filterable_table(
    rows: list[dict],
    date_key: str,
    search_keys: list[str],
    key: str,
    title: str = "فیلتر جدول",
):
    """
    Display a filterable table with Persian date selection,
    search, sorting, and row-count controls.

    Each row must contain a private '_date' field.
    This field is not displayed in the table.
    """

    if not rows:
        st.info("اطلاعاتی برای نمایش وجود ندارد.")
        return

    valid_dates = [
        normalized
        for row in rows
        if (normalized := normalize_date(row.get("_date"))) is not None
    ]

    with st.expander(title):

        search_text = st.text_input(
            "جست‌وجو",
            key=f"{key}_search",
            placeholder="شناسه بازرسی یا عنوان کابل...",
        )

        start_date = None
        end_date = None

        if valid_dates:
            min_date = min(valid_dates)
            max_date = max(valid_dates)

            st.caption("بازه تاریخ بازرسی")

            date_col1, date_col2 = st.columns(2)

            with date_col1:
                start_date = jalali_date_picker(
                    label="از تاریخ",
                    key=f"{key}_start_date",
                    value=min_date,
                )

            with date_col2:
                end_date = jalali_date_picker(
                    label="تا تاریخ",
                    key=f"{key}_end_date",
                    value=max_date,
                )

            if (
                start_date is not None
                and end_date is not None
                and start_date > end_date
            ):
                st.warning("تاریخ شروع نباید بعد از تاریخ پایان باشد.")

        col1, col2 = st.columns(2)

        with col1:
            sort_order = st.selectbox(
                "ترتیب نمایش",
                ["جدیدترین ابتدا", "قدیمی‌ترین ابتدا"],
                key=f"{key}_sort",
            )

        with col2:
            row_limit = st.selectbox(
                "تعداد ردیف‌ها",
                [5, 10, 20, 50, "همه"],
                key=f"{key}_limit",
            )

    filtered_rows = []

    for row in rows:
        row_date = normalize_date(row.get("_date"))

        # Apply date range filter.
        if start_date is not None and end_date is not None:

            if start_date > end_date:
                continue

            if row_date is None or not (
                start_date <= row_date <= end_date
            ):
                continue

        # Apply text search.
        if search_text:
            searchable_text = " ".join(
                str(row.get(field, ""))
                for field in search_keys
            ).casefold()

            if search_text.casefold() not in searchable_text:
                continue

        filtered_rows.append(row)

    # Sort results by inspection date.
    filtered_rows.sort(
        key=lambda row: (
            normalize_date(row.get("_date")) is not None,
            normalize_date(row.get("_date")) or date.min,
        ),
        reverse=(sort_order == "جدیدترین ابتدا"),
    )

    total_count = len(filtered_rows)

    if row_limit != "همه":
        filtered_rows = filtered_rows[:row_limit]

    # Remove private date field before displaying the table.
    display_rows = [
        {
            field: value
            for field, value in row.items()
            if field != "_date"
        }
        for row in filtered_rows
    ]

    st.caption(
        f"تعداد نتایج: {len(display_rows)} از {total_count} مورد"
    )

    if display_rows:
        st.dataframe(
            display_rows,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("موردی با فیلترهای انتخاب‌شده پیدا نشد.")
