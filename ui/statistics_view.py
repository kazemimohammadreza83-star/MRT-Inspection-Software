
import streamlit as st
import pandas as pd
from datetime import date

import config

from data.sample_data import SAMPLE_INSPECTIONS

from services.operator_service import get_all_operators
from services.line_service import get_lines_by_operator
from services.operator_permission_service import get_operator_permissions
from services.cable_service import get_cable_assignments_by_line
from services.inspection_service import get_inspections_by_cable
from services.pdf_report_service import generate_inspection_report

from utils.jalali_calendar import jalali_date_picker


def render_pdf_report_section():
    st.subheader("گزارش PDF بازرسی‌ها")

    operators = get_all_operators()

    if not operators:
        st.info("هیچ بهره‌برداری ثبت نشده است.")
        return

    # Operator selection
    operator_options = {
        operator.name: operator.id
        for operator in operators
    }

    selected_operator_name = st.selectbox(
        "انتخاب بهره‌بردار",
        list(operator_options.keys()),
        key="pdf_operator_select",
    )

    selected_operator_id = operator_options[selected_operator_name]

    # Check operator permissions
    if config.USER_ROLE == "operator":
        permissions = get_operator_permissions(selected_operator_id)

        if not permissions.get("view_pdf_reports", False):
            st.warning("شما مجوز مشاهده گزارش PDF را ندارید.")
            return

    # Line selection
    lines = get_lines_by_operator(selected_operator_id)

    if not lines:
        st.info("برای این بهره‌بردار خط کابلی ثبت نشده است.")
        return

    line_options = {
        line.name: line.id
        for line in lines
    }

    selected_line_name = st.selectbox(
        "انتخاب خط کابل",
        list(line_options.keys()),
        key="pdf_line_select",
    )

    selected_line_id = line_options[selected_line_name]

    # Collect inspections belonging to the selected line
    assignments = get_cable_assignments_by_line(selected_line_id)

    inspections = []

    for assignment in assignments:
        inspections.extend(
            get_inspections_by_cable(assignment.cable_id)
        )

    if not inspections:
        st.info("برای این خط هنوز بازرسی ثبت نشده است.")
        return

    # Find the earliest inspection date
    inspection_dates = [
        inspection.inspection_date
        for inspection in inspections
        if inspection.inspection_date is not None
    ]

    if not inspection_dates:
        st.info("تاریخ معتبری برای بازرسی‌ها ثبت نشده است.")
        return

    earliest_date = min(inspection_dates)
    today = date.today()

    st.divider()
    st.write("**انتخاب بازه زمانی گزارش**")

    col1, col2 = st.columns(2)

    with col1:
        start_date = jalali_date_picker(
            "از تاریخ",
            key="pdf_start_date",
            value=earliest_date,
        )

    with col2:
        end_date = jalali_date_picker(
            "تا تاریخ",
            key="pdf_end_date",
            value=today,
        )

    if start_date is None or end_date is None:
        st.info("لطفاً هر دو تاریخ را انتخاب کنید.")
        return

    if start_date < earliest_date:
        st.warning("تاریخ شروع نمی‌تواند قبل از اولین بازرسی این خط باشد.")
        return

    if start_date > today or end_date > today:
        st.warning("تاریخ انتخاب‌شده نمی‌تواند در آینده باشد.")
        return

    if end_date <= start_date:
        st.warning("تاریخ پایان باید بعد از تاریخ شروع باشد.")
        return

    if not any(
        start_date <= inspection.inspection_date <= end_date
        for inspection in inspections
        if inspection.inspection_date is not None
    ):
        st.info("در بازه زمانی انتخاب‌شده بازرسی‌ای وجود ندارد.")
        return


    st.divider()

    if st.button(
        "ساخت گزارش PDF",
        type="primary",
        use_container_width=True,
        key="generate_pdf_report",
    ):
        try:
            pdf_data = generate_inspection_report(
                line_id=selected_line_id,
                start_date=start_date,
                end_date=end_date,
            )

            st.session_state["generated_pdf_report"] = pdf_data
            st.success("گزارش PDF با موفقیت ساخته شد.")

        except ValueError as error:
            st.warning(str(error))

        except Exception as error:
            st.error(f"خطا در ساخت گزارش: {error}")

    if "generated_pdf_report" in st.session_state:
        st.download_button(
            label="دانلود گزارش PDF",
            data=st.session_state["generated_pdf_report"],
            file_name="MRT_Inspection_Report.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="download_pdf_report",
        )


def render_statistics_page():
    """
    Display the inspection statistics page.

    This page presents general statistics about
    inspection records using demonstration data.

    No actual MRT signal or defect statistics
    are calculated at this stage.
    """

    # ==========================================
    # Page Introduction
    # ==========================================

    st.header("Inspection Statistics")

    st.write(
        "View statistical information about "
        "MRT inspection records."
    )

    st.caption(
        "All statistics displayed on this page "
        "are based on demonstration data."
    )

    st.divider()

    # ==========================================
    # Prepare Inspection Data
    # ==========================================

    inspection_df = pd.DataFrame(SAMPLE_INSPECTIONS)

    # ==========================================
    # General Statistics
    # ==========================================

    st.subheader("General Statistics")

    total_inspections = len(inspection_df)

    completed_inspections = len(
        inspection_df[
            inspection_df["status"] == "Completed"
        ]
    )

    pending_inspections = len(
        inspection_df[
            inspection_df["status"] == "Pending"
        ]
    )

    completion_rate = (
        completed_inspections / total_inspections * 100
        if total_inspections > 0
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Inspections",
            value=total_inspections
        )

    with col2:
        st.metric(
            label="Completed Inspections",
            value=completed_inspections
        )

    with col3:
        st.metric(
            label="Pending Inspections",
            value=pending_inspections
        )

    with col4:
        st.metric(
            label="Completion Rate",
            value=f"{completion_rate:.1f}%"
        )

    st.divider()

    # ==========================================
    # Inspection Status
    # ==========================================

    st.subheader("Inspection Status")

    status_counts = (
        inspection_df["status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Number of Inspections")
    )

    status_col1, status_col2 = st.columns(2)

    with status_col1:

        st.write("**Inspection Status Distribution**")

        if not status_counts.empty:

            st.bar_chart(
                data=status_counts,
                x="Status",
                y="Number of Inspections",
                color = ["#065F46"]
            )

        else:

            st.info("No inspection status information is available.")

    with status_col2:

        st.write("**Status Summary**")

        st.dataframe(
            status_counts,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ==========================================
    # Rope Statistics
    # ==========================================

    st.subheader("Rope Statistics")

    rope_counts = (
        inspection_df["rope_id"]
        .value_counts()
        .rename_axis("Rope ID")
        .reset_index(name="Number of Inspections")
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            label="Number of Registered Ropes",
            value=inspection_df["rope_id"].nunique()
        )

    with col2:

        st.metric(
            label="Average Inspections per Rope",
            value=(
                f"{total_inspections / inspection_df['rope_id'].nunique():.2f}"
                if inspection_df["rope_id"].nunique() > 0
                else "—"
            )
        )

    st.write("**Inspections per Rope**")

    if not rope_counts.empty:

        st.bar_chart(
            data=rope_counts,
            x="Rope ID",
            y="Number of Inspections",
            color = ["#6B1D2F"]
        )

    else:

        st.info("No rope information is available.")

    st.divider()

    # ==========================================
    # Statistical Visualization
    # ==========================================

    st.subheader("Statistical Visualization")

    st.write(
        "The following table provides an overview "
        "of the available inspection records."
    )

    st.dataframe(
        inspection_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "These statistics describe only the sample "
        "inspection records. They do not represent "
        "actual rope condition or MRT analysis results."
    )

    st.divider()
    render_pdf_report_section()