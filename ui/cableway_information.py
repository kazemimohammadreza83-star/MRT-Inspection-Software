
import streamlit as st

import config

from services.operator_service import get_all_operators
from services.line_service import get_lines_by_operator, get_line
from services.cable_service import (
    get_cable,
    get_cable_assignments_by_line,
)
from services.inspection_service import get_inspections_by_cable
from services.analysis_result_service import (
    get_analysis_results_by_inspection,
)
from services.operator_permission_service import get_operator_permissions

from utils.date_utils import to_jalali

from services.analysis_result_service import (
    get_analysis_results_by_inspection,
    get_analysis_results_by_line,
)

from services.inspection_service import get_inspections_by_cable

from services.inspection_file_service import (
    get_files_by_inspection,
    open_inspection_file,
)

from services.analysis_result_service import get_analysis_results_by_line

from ui.table_utils import render_filterable_table
from datetime import date
from utils.jalali_calendar import jalali_date_picker

from services.pdf_report_service import generate_inspection_report


def navigate_to_operator_dashboard():
    st.session_state["return_to_operator_dashboard"] = True


def format_date(value):
    """Format a date in the Jalali calendar."""
    if value is None:
        return "ثبت نشده"

    return to_jalali(value)


def render_cableway_information():
    st.title("اطلاعات خطوط کابل")

    if st.button(
        "بازگشت به داشبورد",
        icon=":material/arrow_back:",
    ):
        navigate_to_operator_dashboard()
        st.rerun()

    operators = get_all_operators()

    if not operators:
        st.info("هنوز هیچ بهره‌برداری ثبت نشده است.")
        return

    operator_options = {
        operator.id: operator.name
        for operator in operators
    }

    selected_operator_id = st.selectbox(
        "انتخاب بهره‌بردار",
        options=list(operator_options.keys()),
        format_func=lambda operator_id: operator_options[operator_id],
        key="database_selected_operator",
    )

    permissions = get_operator_permissions(selected_operator_id)

    if not permissions["view_line_information"]:
        st.warning("دسترسی به اطلاعات خطوط کابل برای شما فعال نیست.")
        return

    selected_line_id = st.session_state.get(
        "database_selected_line_id"
    )

    if selected_line_id:
        selected_line = get_line(selected_line_id)

        if (
            selected_line is not None
            and selected_line.operator_id == selected_operator_id
        ):
            render_operator_line_details(
                selected_line,
                permissions,
            )
            return

        st.session_state.pop(
            "database_selected_line_id",
            None,
        )

    lines = get_lines_by_operator(selected_operator_id)

    if not lines:
        st.info("برای این بهره‌بردار هنوز خط کابلی ثبت نشده است.")
        return

    st.subheader("خطوط کابل")

    search_query = st.text_input(
        "جستجوی نام خط",
        placeholder="نام خط موردنظر را وارد کنید...",
        key=f"cableway_search_{selected_operator_id}",
    )

    # Filter lines by search query
    if search_query:
        lines = [
            line for line in lines
            if search_query.casefold() in line.name.casefold()
        ]

    if not lines:
        st.info("خطی با این نام پیدا نشد.")
        return

    # Reset pagination when the search query changes
    search_state_key = f"cableway_last_search_{selected_operator_id}"
    page_key = f"cableway_page_{selected_operator_id}"

    if st.session_state.get(search_state_key) != search_query:
        st.session_state[search_state_key] = search_query
        st.session_state[page_key] = 1

    # Display six lines per page
    items_per_page = 6
    total_pages = (len(lines) + items_per_page - 1) // items_per_page

    current_page = st.session_state.get(page_key, 1)
    current_page = min(max(current_page, 1), total_pages)
    st.session_state[page_key] = current_page

    start_index = (current_page - 1) * items_per_page
    end_index = start_index + items_per_page

    visible_lines = lines[start_index:end_index]

    # Display line cards in three columns
    columns = st.columns(3)

    for index, line in enumerate(visible_lines):
        with columns[index % 3]:
            with st.container(border=True):
                st.markdown(f"**{line.name}**")

                if st.button(
                    "مشاهده اطلاعات",
                    key=f"view_line_{line.id}",
                    use_container_width=True,
                ):
                    st.session_state[
                        "database_selected_line_id"
                    ] = line.id
                    st.rerun()

    # Pagination controls
    if total_pages > 1:
        st.divider()

        previous_col, page_col, next_col = st.columns([1, 2, 1])

        with previous_col:
            if st.button(
                "صفحه قبل",
                disabled=current_page == 1,
                use_container_width=True,
                key=f"previous_page_{selected_operator_id}",
            ):
                st.session_state[page_key] -= 1
                st.rerun()

        with page_col:
            st.markdown(
                f"<div style='text-align: center; padding-top: 8px;'>"
                f"صفحه {current_page} از {total_pages}"
                f"</div>",
                unsafe_allow_html=True,
            )

        with next_col:
            if st.button(
                "صفحه بعد",
                disabled=current_page == total_pages,
                use_container_width=True,
                key=f"next_page_{selected_operator_id}",
            ):
                st.session_state[page_key] += 1
                st.rerun()

def render_operator_line_details(line, permissions):
    st.subheader(f"اطلاعات خط: {line.name}")

    if st.button(
        "بازگشت به فهرست خطوط",
        icon=":material/arrow_back:",
    ):
        st.session_state.pop(
            "database_selected_line_id",
            None,
        )
        st.rerun()

    assignments = get_cable_assignments_by_line(line.id)



    active_assignment = next(
        (
            assignment
            for assignment in assignments
            if assignment.removed_at is None
        ),
        None,
    )

    info_col1, info_col2 = st.columns(2)

    with st.expander("اطلاعات خط و کابل", expanded=False):

        info_col1, info_col2 = st.columns(2)

        with info_col1:
            with st.container(border=True):
                st.markdown("**اطلاعات خط**")
                st.write(f"نام خط: {line.name}")
                st.caption(f"شناسه خط: {line.id}")

        with info_col2:
            with st.container(border=True):
                st.markdown("**اطلاعات کابل**")

                if permissions["view_cable_information"]:
                    if active_assignment is None:
                        st.info("در حال حاضر کابلی برای این خط ثبت نشده است.")
                    else:
                        cable = get_cable(active_assignment.cable_id)

                        if cable is not None:
                            st.write(
                                f"شناسه کابل: {cable.designation or 'بدون شناسه'}"
                            )
                            st.write(
                                f"تاریخ نصب: {format_date(active_assignment.installed_at)}"
                            )

                    if assignments:
                        with st.expander("تاریخچه کابل‌های خط"):
                            for assignment in assignments:
                                cable = get_cable(assignment.cable_id)

                                if cable is None:
                                    continue

                                st.markdown(
                                    f"**کابل:** {cable.designation or 'بدون شناسه'}"
                                )
                                st.write(
                                    f"تاریخ نصب: {format_date(assignment.installed_at)}"
                                )
                                st.write(
                                    f"تاریخ برداشت: {format_date(assignment.removed_at)}"
                                )

                                if assignment.replacement_reason:
                                    st.write(
                                        f"علت تعویض: {assignment.replacement_reason}"
                                    )

                                st.divider()
                else:
                    st.info("دسترسی به اطلاعات کابل برای شما فعال نیست.")
    all_inspections = []

    for assignment in assignments:
        inspections = get_inspections_by_cable(
            assignment.cable_id
        )
        all_inspections.extend(inspections)

    all_inspections.sort(
        key=lambda inspection: (
            inspection.inspection_date is not None,
            inspection.inspection_date,
        ),
        reverse=True,
    )


    tab_labels = []

    if permissions["view_inspection_history"]:
        tab_labels.append("سوابق بازرسی")

    tab_labels.append("فایل‌های پیوست")

    if permissions["view_analysis_results"]:
        tab_labels.append("نتایج تحلیل")

    tabs = st.tabs(tab_labels)
    tab_index = 0

    # Inspection history tab
    if permissions["view_inspection_history"]:
        with tabs[tab_index]:
            inspection_rows = []

            for inspection in all_inspections:
                cable = get_cable(inspection.cable_id)

                inspection_rows.append({
                    "_date": inspection.inspection_date,
                    "شناسه بازرسی": inspection.id,
                    "تاریخ بازرسی": format_date(inspection.inspection_date),
                    "عنوان کابل": (
                        cable.designation
                        if cable and cable.designation
                        else "بدون عنوان"
                    ),
                })
            with st.expander("جدول سوابق بازرسی", expanded=False):
                render_filterable_table(
                    rows=inspection_rows,
                    date_key="_date",
                    search_keys=["شناسه بازرسی", "عنوان کابل"],
                    key=f"operator_inspections_{line.id}",
                    title="فیلتر سوابق بازرسی",
                )

        tab_index += 1

    # Inspection attachments tab
    with tabs[tab_index]:
        if not all_inspections:
            st.info("برای این خط بازرسی ثبت‌شده‌ای وجود ندارد.")

        for inspection in all_inspections:
            files = get_files_by_inspection(inspection.id)

            with st.expander(
                f"بازرسی {format_date(inspection.inspection_date)}"
            ):
                if not files:
                    st.info("فایلی برای این بازرسی ثبت نشده است.")
                    continue

                for file_record in files:
                    try:
                        with open_inspection_file(file_record.id) as file_data:
                            st.download_button(
                                label=f"دانلود {file_record.original_filename}",
                                data=file_data.read(),
                                file_name=file_record.original_filename,
                                mime="application/octet-stream",
                                key=f"operator_download_{file_record.id}",
                                use_container_width=True,
                            )

                    except Exception:
                        st.error(
                            f"دریافت فایل {file_record.original_filename} "
                            "با خطا مواجه شد."
                        )

    tab_index += 1

    # Analysis results tab
    if permissions["view_analysis_results"]:
        with tabs[tab_index]:
            analysis_results = get_analysis_results_by_line(line.id)

            analysis_rows = []

            for inspection, result, cable in analysis_results:
                analysis_rows.append({
                    "_date": inspection.inspection_date,
                    "شناسه بازرسی": inspection.id,
                    "تاریخ بازرسی": format_date(inspection.inspection_date),
                    "عنوان کابل": cable.designation or "بدون عنوان",
                    "بیشترین LMA": (
                        f"{result.max_lma:.2f}%"
                        if result.max_lma is not None
                        else "ثبت نشده"
                    ),
                    "وضعیت کابل": result.cable_status or "ثبت نشده",
                })

            render_filterable_table(
                rows=analysis_rows,
                date_key="_date",
                search_keys=["شناسه بازرسی", "عنوان کابل"],
                key=f"operator_analysis_{line.id}",
                title="فیلتر نتایج تحلیل",
            )


    # ==========================================
    # PDF Inspection Report
    # ==========================================

    if permissions.get("view_pdf_reports", False):

        st.divider()
        st.markdown("### گزارش PDF بازرسی‌ها")

        valid_dates = [
            item.inspection_date
            for item in all_inspections
            if item.inspection_date is not None
        ]

        if not valid_dates:
            st.info("برای این خط بازرسی ثبت‌شده‌ای وجود ندارد.")

        else:
            earliest_date = min(valid_dates)
            today = date.today()

            st.write("بازه زمانی گزارش را انتخاب کنید.")

            col1, col2 = st.columns(2)

            with col1:
                start_date = jalali_date_picker(
                    label="از تاریخ",
                    key=f"pdf_start_{line.id}",
                    value=earliest_date,
                )

            with col2:
                end_date = jalali_date_picker(
                    label="تا تاریخ",
                    key=f"pdf_end_{line.id}",
                    value=today,
                )



            # بررسی انتخاب تاریخ‌ها
            if start_date is None or end_date is None:
                st.info("لطفاً تاریخ شروع و پایان را انتخاب کنید.")

            elif start_date < earliest_date:
                st.warning(
                    "تاریخ شروع نمی‌تواند قبل از اولین بازرسی ثبت‌شده باشد."
                )

            elif start_date > today:
                st.warning("تاریخ شروع نمی‌تواند در آینده باشد.")

            elif end_date > today:
                st.warning("تاریخ پایان نمی‌تواند در آینده باشد.")

            elif end_date < start_date:
                st.warning(
                    "تاریخ پایان نمی‌تواند قبل از تاریخ شروع باشد."
                )

            elif not any(
                start_date <= item.inspection_date <= end_date
                for item in all_inspections
                if item.inspection_date is not None
            ):
                st.info(
                    "در بازه زمانی انتخاب‌شده هیچ بازرسی‌ای ثبت نشده است."
                )

            else:
                if st.button(
                    "ساخت گزارش PDF",
                    key=f"generate_pdf_{line.id}",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        pdf_data = generate_inspection_report(
                            line_id=line.id,
                            start_date=start_date,
                            end_date=end_date,
                        )

                        st.session_state[
                            f"pdf_report_{line.id}"
                        ] = pdf_data

                        st.success("گزارش PDF با موفقیت ساخته شد.")

                    except ValueError as error:
                        st.warning(str(error))

                    except Exception as error:
                        st.error(f"خطا در ساخت گزارش PDF: {error}")

                # دکمه دانلود گزارش
                report_key = f"pdf_report_{line.id}"

                if report_key in st.session_state:
                    st.download_button(
                        label="دانلود گزارش PDF",
                        data=st.session_state[report_key],
                        file_name=f"MRT_Report_{line.name}.pdf",
                        mime="application/pdf",
                        key=f"download_pdf_{line.id}",
                        use_container_width=True,
                    )

    else:
        st.info("دسترسی به گزارش PDF برای این بهره‌بردار فعال نیست.")
