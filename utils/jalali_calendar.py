
import streamlit as st

from datetime import date
from persiantools.jdatetime import JalaliDate

from utils.date_utils import (
    jalali_month_info,
    jalali_to_gregorian,
    to_jalali,
)


MONTH_NAMES = [
    "فروردین", "اردیبهشت", "خرداد",
    "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر",
    "دی", "بهمن", "اسفند",
]

WEEKDAY_NAMES = ["ش", "ی", "د", "س", "چ", "پ", "ج"]


def _set_selected_date(key, selected_date):
    """
    Save the selected Gregorian date in Streamlit session state.
    """

    st.session_state[key] = selected_date


def jalali_date_picker(
    label: str,
    key: str,
    value: date | None = None,
) -> date | None:
    """
    Display a compact Jalali date picker.
    Return the selected date as a Gregorian date.
    """

    selected_key = f"{key}_selected"

    if selected_key not in st.session_state:
        st.session_state[selected_key] = value
    elif st.session_state[selected_key] is None and value is not None:
        st.session_state[selected_key] = value

    selected_date = st.session_state[selected_key]

    if selected_date is not None:
        initial_jalali = JalaliDate(selected_date)
        initial_year = initial_jalali.year
        initial_month = initial_jalali.month
    else:
        today = JalaliDate.today()
        initial_year = today.year
        initial_month = today.month

    year_key = f"{key}_year"
    month_key = f"{key}_month"

    if year_key not in st.session_state:
        st.session_state[year_key] = initial_year

    if month_key not in st.session_state:
        st.session_state[month_key] = initial_month

    with st.popover(
        f"📅 {label}: {to_jalali(selected_date) if selected_date else 'انتخاب تاریخ'}"
    ):
        st.markdown(
            """
            <style>
            div[data-testid="stPopoverBody"] {
                width: 300px !important;
                max-width: 90vw !important;
            }

            div[data-testid="stPopoverBody"] div[data-testid="stButton"] button {
                min-height: 32px;
                padding: 0.1rem 0.2rem;
                font-size: 0.85rem;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        year_col, month_col = st.columns(2)

        with year_col:
            selected_year = st.selectbox(
                "سال",
                options=list(range(1300, 1501)),
                key=year_key,
            )

        with month_col:
            selected_month = st.selectbox(
                "ماه",
                options=list(range(1, 13)),
                format_func=lambda month: MONTH_NAMES[month - 1],
                key=month_key,
            )

        st.divider()

        weekday_cols = st.columns(7)

        for column, weekday in zip(
            weekday_cols,
            WEEKDAY_NAMES,
        ):
            column.markdown(
                f"<div style='text-align:center'><b>{weekday}</b></div>",
                unsafe_allow_html=True,
            )

        days_in_month, starting_weekday = jalali_month_info(
            selected_year,
            selected_month,
        )

        for row in range(6):
            day_cols = st.columns(7)

            for col_index, column in enumerate(day_cols):
                cell_index = row * 7 + col_index
                day = cell_index - starting_weekday + 1

                if 1 <= day <= days_in_month:
                    gregorian_date = jalali_to_gregorian(
                        selected_year,
                        selected_month,
                        day,
                    )

                    is_selected = (
                        selected_date == gregorian_date
                    )

                    with column:
                        st.button(
                            str(day),
                            key=f"{key}_day_{selected_year}_{selected_month}_{day}",
                            type=(
                                "primary"
                                if is_selected
                                else "secondary"
                            ),
                            use_container_width=True,
                            on_click=_set_selected_date,
                            args=(selected_key, gregorian_date),
                        )
                else:
                    column.write("")

    return st.session_state[selected_key]
