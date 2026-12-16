
import streamlit as st
from datetime import date

import config

from utils.jalali_calendar import jalali_date_picker
from utils.date_utils import to_jalali
from ui.layout import navigate_to_dashboard

from services.operator_service import get_all_operators, get_operator
from services.line_service import create_line, get_line, get_lines_by_operator
from services.cable_service import (
    create_cable,
    get_cable,
    get_all_cables,
    get_cable_assignments_by_line,
    assign_cable_to_line,
    replace_cable,
)
from services.inspection_service import get_inspections_by_cable

from services.inspection_file_service import (
    get_files_by_inspection,
    open_inspection_file,
)
from services.inspection_file_service import upload_inspection_file
from services.analysis_result_service import (
    get_analysis_results_by_inspection,
)

from database.connection import DATABASE_PATH, SessionLocal
from database.models import CablewayLineDB

from services.pdf_report_service import generate_inspection_report

from datetime import date
from utils.jalali_calendar import jalali_date_picker

from services.inspection_service import create_inspection, get_inspections_by_cable


def format_date(value):
    if value is None:
        return "ثبت نشده"
    return to_jalali(value)




def render_cableway_management():
    st.title("مدیریت خطوط کابل")
    st.caption("مشاهده و مدیریت خطوط کابل بهره‌برداران")

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    if "cable_operation_success" in st.session_state:
        st.success(
            st.session_state.pop("cable_operation_success")
        )

    selected_line_id = st.session_state.get("selected_line_id")

    if selected_line_id:
        render_cableway_details(selected_line_id)
        return

    operators = get_all_operators()

    operator_names = {
        operator.id: operator.name
        for operator in operators
    }

    lines = []
    for operator in operators:
        lines.extend(get_lines_by_operator(operator.id))

    search_col, operator_col = st.columns([2, 1])

    with search_col:
        search_text = st.text_input(
            "جست‌وجوی خط",
            placeholder="نام خط...",
        )

    with operator_col:
        operator_options = {
            "همه بهره‌برداران": None,
            **{
                operator.name: operator.id
                for operator in operators
            },
        }

        selected_operator_name = st.selectbox(
            "بهره‌بردار",
            options=list(operator_options.keys()),
        )

    selected_operator_id = operator_options[selected_operator_name]

    filtered_lines = [
        line for line in lines
        if (
            search_text.strip().casefold() in line.name.casefold()
            and (
                selected_operator_id is None
                or line.operator_id == selected_operator_id
            )
        )
    ]

    # st.divider()

    # Compact statistics
    st.markdown(
        """
        <style>
        /* Compact statistics */
        div[data-testid="stMetric"] {
            padding: 6px 12px;
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 8px;
        }

        div[data-testid="stMetricLabel"] {
            font-size: 13px;
        }

        div[data-testid="stMetricValue"] {
            font-size: 23px;
        }

        /* Reduce divider spacing only */
        hr {
            margin-top: 0.4rem;
            margin-bottom: 0.4rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("تعداد کل خطوط", len(lines))
    col2.metric("تعداد بهره‌برداران", len(operators))
    col3.metric("نتایج جست‌وجو", len(filtered_lines))

    # st.divider()

    with st.expander("➕ افزودن خط جدید"):
        if "line_creation_success" in st.session_state:
            st.success(
                st.session_state.pop("line_creation_success")
            )

        if not operators:
            st.warning(
                "ابتدا باید حداقل یک بهره‌بردار ثبت کنید."
            )
        else:
            with st.form("add_cableway_line_form"):
                line_name = st.text_input("نام خط کابل")

                selected_new_operator_id = st.selectbox(
                    "بهره‌بردار",
                    options=list(operator_names.keys()),
                    format_func=lambda operator_id: (
                        operator_names[operator_id]
                    ),
                )

                submitted = st.form_submit_button(
                    "ثبت خط جدید",
                    use_container_width=True,
                )

            if submitted:
                try:
                    create_line(
                        operator_id=selected_new_operator_id,
                        name=line_name,
                    )

                    st.session_state["line_creation_success"] = (
                        f"خط «{line_name.strip()}» با موفقیت ثبت شد."
                    )
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    # st.divider()
    st.subheader("فهرست خطوط")

    if not filtered_lines:
        st.info("خطی با مشخصات موردنظر پیدا نشد.")
        return

    # Display only three lines per page.
    page_size = 3

    total_pages = max(
        1,
        (len(filtered_lines) + page_size - 1) // page_size,
    )

    if "cableway_page" not in st.session_state:
        st.session_state["cableway_page"] = 1

    current_page = min(
        st.session_state["cableway_page"],
        total_pages,
    )
    st.session_state["cableway_page"] = current_page

    start_index = (current_page - 1) * page_size
    page_lines = filtered_lines[
        start_index:start_index + page_size
    ]

    columns = st.columns(3)

    for column, line in zip(columns, page_lines):
        with column:
            with st.container(border=True):
                st.markdown(f"**{line.name}**")
                st.caption(
                    f"بهره‌بردار: "
                    f"{operator_names.get(line.operator_id, 'نامشخص')}"
                )

                st.caption(f"شناسه: {line.id}")

                if st.button(
                    "مشاهده جزئیات",
                    key=f"line_details_{line.id}",
                    use_container_width=True,
                ):
                    st.session_state["selected_line_id"] = line.id
                    st.rerun()

    if total_pages > 1:
        # st.divider()
        previous_col, page_col, next_col = st.columns([1, 2, 1])

        with previous_col:
            if st.button(
                "صفحه قبلی",
                disabled=current_page == 1,
                use_container_width=True,
            ):
                st.session_state["cableway_page"] -= 1
                st.rerun()

        with page_col:
            st.markdown(
                f"<div style='text-align:center; padding-top:8px;'>"
                f"صفحه {current_page} از {total_pages}"
                f"</div>",
                unsafe_allow_html=True,
            )

        with next_col:
            if st.button(
                "صفحه بعدی",
                disabled=current_page == total_pages,
                use_container_width=True,
            ):
                st.session_state["cableway_page"] += 1
                st.rerun()

def render_cableway_details(line_id):
    line = get_line(line_id)

    if line is None:
        st.error("خط کابل موردنظر پیدا نشد.")
        if st.button("بازگشت به فهرست"):
            st.session_state.pop("selected_line_id", None)
            st.rerun()
        return

    operator = get_operator(line.operator_id)

    if st.button(
        "بازگشت به فهرست خطوط",
        icon=":material/arrow_back:",
    ):
        st.session_state.pop("selected_line_id", None)
        st.rerun()

    # ==========================================
    # Line Information
    # ==========================================

    assignments = get_cable_assignments_by_line(line.id)

    active_assignment = next(
        (
            assignment for assignment in assignments
            if assignment.removed_at is None
        ),
        None,
    )

    active_cable = (
        get_cable(active_assignment.cable_id)
        if active_assignment is not None
        else None
    )

    info_col1, info_col2, info_col3 = st.columns([1, 1.5, 1.5])

    with info_col1:
        with st.container(border=True):
            st.caption("شناسه خط")
            st.markdown(f"**{line.id}**")

    with info_col2:
        with st.container(border=True):
            st.caption("اطلاعات خط")
            st.markdown(f"**{line.name}**")
            st.caption(
                f"بهره‌بردار: "
                f"{operator.name if operator else 'نامشخص'}"
            )

    with info_col3:
        with st.container(border=True):
            with st.expander("کابل فعال", expanded=False):
                if active_cable is None:
                    st.warning(
                        "در حال حاضر کابلی به این خط تخصیص داده نشده است."
                    )
                else:
                    row1_col1, row1_col2 = st.columns(2)

                    with row1_col1:
                        st.caption("عنوان کابل")
                        st.write(active_cable.designation or "بدون عنوان")

                    with row1_col2:
                        st.caption("تاریخ نصب")
                        st.write(format_date(active_assignment.installed_at))

    # ==========================================
    # Management and New Inspection
    # ==========================================

    if "inspection_success_message" in st.session_state:
        st.success(
            st.session_state.pop("inspection_success_message")
        )

    management_col, inspection_col = st.columns(2)

    with management_col:
        with st.expander("🔧 مدیریت کابل خط", expanded=False):

            installation_date = jalali_date_picker(
                label="تاریخ نصب یا تعویض",
                key=f"cable_installation_date_{line_id}",
                value=date.today(),
            )

            all_cables = get_all_cables()

            available_cables = [
                cable for cable in all_cables
                if (
                    active_cable is None
                    or cable.id != active_cable.id
                )
            ]

            with st.form(f"manage_cable_form_{line_id}"):
                assignment_mode = st.radio(
                    "عملیات",
                    options=["انتخاب کابل موجود", "تعریف کابل جدید"],
                    horizontal=True,
                )

                selected_cable_id = None
                new_designation = ""

                if assignment_mode == "انتخاب کابل موجود":
                    if available_cables:
                        selected_cable_id = st.selectbox(
                            "کابل موردنظر",
                            options=[
                                cable.id for cable in available_cables
                            ],
                            format_func=lambda cable_id: next(
                                (
                                    f"{cable.designation or 'بدون عنوان'} "
                                    f"({cable_id})"
                                    for cable in available_cables
                                    if cable.id == cable_id
                                ),
                                cable_id,
                            ),
                        )
                    else:
                        st.info(
                            "کابل دیگری برای انتخاب وجود ندارد."
                        )
                else:
                    new_designation = st.text_input("عنوان کابل")

                replacement_reason = ""

                if active_assignment is not None:
                    replacement_reason = st.text_input(
                        "دلیل تعویض کابل"
                    )

                submit_cable = st.form_submit_button(
                    "ثبت عملیات کابل",
                    use_container_width=True,
                )

            if submit_cable:
                try:
                    if installation_date is None:
                        raise ValueError(
                            "ابتدا تاریخ نصب یا تعویض را انتخاب کن."
                        )

                    if (
                        assignment_mode == "انتخاب کابل موجود"
                        and selected_cable_id is None
                    ):
                        raise ValueError(
                            "ابتدا یک کابل انتخاب کن."
                        )

                    if assignment_mode == "تعریف کابل جدید":
                        if not new_designation.strip():
                            raise ValueError(
                                "عنوان کابل را وارد کن."
                            )

                        selected_cable_id = create_cable(
                            new_designation
                        )

                    if active_assignment is None:
                        assign_cable_to_line(
                            line_id=line.id,
                            cable_id=selected_cable_id,
                            installed_at=installation_date,
                        )
                        success_message = (
                            "کابل با موفقیت به خط اختصاص داده شد."
                        )
                    else:
                        replace_cable(
                            line_id=line.id,
                            new_cable_id=selected_cable_id,
                            replacement_date=installation_date,
                            replacement_reason=replacement_reason,
                        )
                        success_message = (
                            "کابل خط با موفقیت تعویض شد."
                        )

                    st.session_state[
                        "cable_operation_success"
                    ] = success_message

                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    with inspection_col:
        with st.expander("ثبت بازرسی جدید", expanded=False):

            if active_cable is None:
                st.warning(
                    "برای ثبت بازرسی، ابتدا باید یک کابل فعال "
                    "به این خط اختصاص دهید."
                )
            else:
                inspection_date = jalali_date_picker(
                    label="تاریخ بازرسی",
                    key=f"inspection_date_{line_id}",
                    value=date.today(),
                )

                uploaded_files = st.file_uploader(
                    "فایل‌های مربوط به بازرسی (اختیاری)",
                    accept_multiple_files=True,
                    key=f"inspection_files_{line_id}",
                    help=(
                        "می‌توانید یک یا چند فایل مربوط به "
                        "این بازرسی انتخاب کنید."
                    ),
                )

                if st.button(
                    "ثبت بازرسی",
                    key=f"register_inspection_{line_id}",
                    use_container_width=True,
                    type="primary",
                ):
                    try:
                        if inspection_date is None:
                            raise ValueError(
                                "لطفاً تاریخ بازرسی را انتخاب کنید."
                            )

                        inspection_id = create_inspection(
                            cable_id=active_cable.id,
                            inspection_date=inspection_date,
                        )

                        successful_files = 0
                        failed_files = []

                        for uploaded_file in uploaded_files or []:
                            try:
                                upload_inspection_file(
                                    inspection_id=inspection_id,
                                    file_obj=uploaded_file,
                                )
                                successful_files += 1

                            except Exception as error:
                                failed_files.append(
                                    f"{uploaded_file.name}: {error}"
                                )

                        if failed_files:
                            st.warning(
                                "بازرسی ثبت شد، اما برخی فایل‌ها "
                                "ذخیره نشدند."
                            )

                            for error_message in failed_files:
                                st.write(error_message)

                        st.session_state[
                            "inspection_success_message"
                        ] = (
                            f"بازرسی با موفقیت ثبت شد. "
                            f"شناسه: {inspection_id} | "
                            f"تعداد فایل‌های ذخیره‌شده: "
                            f"{successful_files}"
                        )

                        st.rerun()

                    except ValueError as error:
                        st.error(str(error))

                    except Exception as error:
                        st.error(f"خطا در ثبت بازرسی: {error}")

    # ==========================================
    # Inspection Data
    # ==========================================

    inspections = []

    for assignment in assignments:
        inspections.extend(
            get_inspections_by_cable(assignment.cable_id)
        )

    inspections.sort(
        key=lambda item: (
            item.inspection_date is not None,
            item.inspection_date,
        ),
        reverse=True,
    )

    # ==========================================
    # History, Inspections, Files and Analysis
    # ==========================================

    history_col, inspections_col, files_col, analysis_col = (
        st.columns(4)
    )

    with history_col:
        with st.expander("تاریخچه کابل", expanded=False):

            if not assignments:
                st.info(
                    "برای این خط سابقه تخصیص کابلی ثبت نشده است."
                )
            else:
                history_rows = []

                for assignment in assignments:
                    cable = get_cable(assignment.cable_id)

                    if cable is None:
                        continue

                    history_rows.append({
                        "عنوان کابل": (
                            cable.designation or "بدون عنوان"
                        ),
                        "شناسه کابل": cable.id,
                        "تاریخ نصب": format_date(
                            assignment.installed_at
                        ),
                        "تاریخ برداشت": format_date(
                            assignment.removed_at
                        ),
                        "وضعیت": (
                            "فعال"
                            if assignment.removed_at is None
                            else "تعویض‌شده"
                        ),
                        "دلیل تعویض": (
                            assignment.replacement_reason or "—"
                        ),
                    })

                if history_rows:
                    st.dataframe(
                        history_rows,
                        use_container_width=True,
                        hide_index=True,
                    )

    with inspections_col:
        with st.expander("سوابق بازرسی", expanded=False):

            if not inspections:
                st.info(
                    "هنوز بازرسی‌ای برای این خط ثبت نشده است."
                )
            else:
                inspection_rows = []

                for inspection in inspections:
                    cable = get_cable(inspection.cable_id)

                    inspection_rows.append({
                        "شناسه بازرسی": inspection.id,
                        "تاریخ بازرسی": format_date(
                            inspection.inspection_date
                        ),
                        "عنوان کابل": (
                            cable.designation
                            if cable and cable.designation
                            else "بدون عنوان"
                        ),
                    })

                st.dataframe(
                    inspection_rows,
                    use_container_width=True,
                    hide_index=True,
                )

    with files_col:
        with st.expander("فایل‌های پیوست", expanded=False):

            if not inspections:
                st.info(
                    "هنوز بازرسی‌ای برای این خط ثبت نشده است."
                )

            for inspection in inspections:
                files = get_files_by_inspection(inspection.id)

                with st.expander(
                    f"بازرسی مورخ "
                    f"{format_date(inspection.inspection_date)}"
                ):
                    if not files:
                        st.info(
                            "فایلی برای این بازرسی ثبت نشده است."
                        )
                        continue

                    for file_record in files:
                        try:
                            with open_inspection_file(
                                file_record.id
                            ) as file_data:
                                st.download_button(
                                    label=(
                                        f"دانلود "
                                        f"{file_record.original_filename}"
                                    ),
                                    data=file_data.read(),
                                    file_name=(
                                        file_record.original_filename
                                    ),
                                    mime="application/octet-stream",
                                    key=(
                                        f"download_inspection_file_"
                                        f"{file_record.id}"
                                    ),
                                    use_container_width=True,
                                )

                        except Exception as error:
                            st.error(
                                f"خطا در دریافت فایل "
                                f"{file_record.original_filename}: "
                                f"{error}"
                            )

    with analysis_col:
        with st.expander("نتایج تحلیلی", expanded=False):

            analysis_rows = []

            for inspection in inspections:
                results = get_analysis_results_by_inspection(
                    inspection.id
                )

                for result in results:
                    analysis_rows.append({
                        "شناسه بازرسی": inspection.id,
                        "بیشترین LMA": (
                            f"{result.max_lma:.2f}%"
                            if result.max_lma is not None
                            else "ثبت نشده"
                        ),
                        "وضعیت کابل": (
                            result.cable_status or "ثبت نشده"
                        ),
                    })

            if analysis_rows:
                st.dataframe(
                    analysis_rows,
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info(
                    "هنوز نتیجه تحلیلی برای این خط ثبت نشده است."
                )

    # ==========================================
    # PDF Inspection Report
    # ==========================================

    # st.divider()
    st.subheader("گزارش PDF بازرسی‌ها")

    inspection_dates = [
        inspection.inspection_date
        for inspection in inspections
        if inspection.inspection_date is not None
    ]

    if not inspection_dates:
        st.info(
            "برای این خط بازرسی تاریخ‌داری ثبت نشده است."
        )

    else:
        earliest_date = min(inspection_dates)
        today = date.today()

        date_col1, date_col2 = st.columns(2)

        with date_col1:
            report_start_date = jalali_date_picker(
                label="از تاریخ",
                key=f"employer_pdf_start_{line.id}",
                value=earliest_date,
            )

        with date_col2:
            report_end_date = jalali_date_picker(
                label="تا تاریخ",
                key=f"employer_pdf_end_{line.id}",
                value=today,
            )

        pdf_key = f"employer_pdf_report_{line.id}"

        if st.button(
            "ساخت گزارش PDF",
            key=f"generate_employer_pdf_{line.id}",
            use_container_width=True,
            type="primary",
        ):
            st.session_state.pop(pdf_key, None)

            try:
                if (
                    report_start_date is None
                    or report_end_date is None
                ):
                    raise ValueError(
                        "لطفاً هر دو تاریخ را انتخاب کنید."
                    )

                if report_start_date > report_end_date:
                    raise ValueError(
                        "تاریخ شروع نباید بعد از تاریخ پایان باشد."
                    )

                if (
                    report_start_date > today
                    or report_end_date > today
                ):
                    raise ValueError(
                        "تاریخ انتخاب‌شده نمی‌تواند در آینده باشد."
                    )

                pdf_data = generate_inspection_report(
                    line_id=line.id,
                    start_date=report_start_date,
                    end_date=report_end_date,
                )

                st.session_state[pdf_key] = pdf_data
                st.success(
                    "گزارش PDF با موفقیت ساخته شد."
                )

            except ValueError as error:
                st.error(str(error))

            except Exception as error:
                st.error(
                    f"خطا در ساخت گزارش PDF: {error}"
                )

        if pdf_key in st.session_state:
            st.download_button(
                label="دانلود گزارش PDF",
                data=st.session_state[pdf_key],
                file_name=f"inspection_report_{line.id}.pdf",
                mime="application/pdf",
                key=f"download_employer_pdf_{line.id}",
                use_container_width=True,
            )
