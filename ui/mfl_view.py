
import streamlit as st
import config

from ui.layout import navigate_to_dashboard

from services.operator_service import get_all_operators
from services.line_service import get_lines_by_operator
from services.cable_service import (
    get_cable,
    get_cable_assignments_by_line,
)
from services.inspection_service import get_inspections_by_cable
from services.analysis_result_service import (
    get_analysis_results_by_inspection,
)

from utils.date_utils import to_jalali


def format_date(value):
    """Format a date in the Jalali calendar."""
    if value is None:
        return "ثبت نشده"

    return to_jalali(value)


def get_available_inspections():
    """Collect all inspections and their related line and cable information."""
    inspection_records = {}

    operators = get_all_operators()

    for operator in operators:
        lines = get_lines_by_operator(operator.id)

        for line in lines:
            assignments = get_cable_assignments_by_line(line.id)

            for assignment in assignments:
                cable = get_cable(assignment.cable_id)

                if cable is None:
                    continue

                inspections = get_inspections_by_cable(cable.id)

                for inspection in inspections:
                    inspection_records[inspection.id] = {
                        "inspection": inspection,
                        "operator": operator,
                        "line": line,
                        "cable": cable,
                    }

    return sorted(
        inspection_records.values(),
        key=lambda item: (
            item["inspection"].inspection_date is not None,
            item["inspection"].inspection_date,
        ),
        reverse=True,
    )


def render_mfl_page():
    """Display database-backed MFL analysis results."""

    st.title("نتایج تحلیل MFL")
    st.caption("بررسی نتایج تحلیل شار نشتی مغناطیسی کابل")

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    inspection_records = get_available_inspections()

    if not inspection_records:
        st.info("هنوز هیچ بازرسی‌ای در سامانه ثبت نشده است.")
        return

    inspection_options = {
        item["inspection"].id: (
            f'{format_date(item["inspection"].inspection_date)} | '
            f'{item["line"].name} | '
            f'{item["cable"].designation or "بدون عنوان"}'
        )
        for item in inspection_records
    }

    st.subheader("انتخاب بازرسی")

    selected_inspection_id = st.selectbox(
        "بازرسی موردنظر را انتخاب کنید",
        options=list(inspection_options.keys()),
        format_func=lambda inspection_id: inspection_options[inspection_id],
        key="mfl_selected_inspection",
    )

    selected_record = next(
        item
        for item in inspection_records
        if item["inspection"].id == selected_inspection_id
    )

    inspection = selected_record["inspection"]
    operator = selected_record["operator"]
    line = selected_record["line"]
    cable = selected_record["cable"]

    st.divider()
    st.subheader("مشخصات بازرسی")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("تاریخ بازرسی", format_date(inspection.inspection_date))
        st.write(f"**بهره‌بردار:** {operator.name}")
        st.write(f"**خط کابل:** {line.name}")

    with col2:
        st.metric(
            "شناسه بازرسی",
            inspection.id[:12],
        )
        st.write(
            f"**عنوان کابل:** {cable.designation or 'بدون عنوان'}"
        )

    st.divider()
    st.subheader("نتایج تحلیل")

    analysis_results = get_analysis_results_by_inspection(
        inspection.id
    )

    if not analysis_results:
        st.info(
            "برای این بازرسی هنوز نتیجه تحلیلی ثبت نشده است."
        )
        return

    for index, result in enumerate(analysis_results, start=1):
        with st.container(border=True):
            st.markdown(f"**نتیجه تحلیل شماره {index}**")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "بیشترین LMA",
                    (
                        f"{result.max_lma:.2f}%"
                        if result.max_lma is not None
                        else "ثبت نشده"
                    ),
                )

            with col2:
                st.metric(
                    "وضعیت کابل",
                    result.cable_status or "ثبت نشده",
                )

            if result.details:
                with st.expander("جزئیات تحلیل"):
                    st.json(result.details)

    st.caption(
        "نمایش نتایج بر اساس اطلاعات ثبت‌شده در پایگاه داده انجام می‌شود. "
        "تحلیل سیگنال و تشخیص خودکار عیوب هنوز پیاده‌سازی نشده است."
    )
