
import streamlit as st
import config

from services.operator_service import get_all_operators
from services.line_service import get_lines_by_operator
from services.cable_service import get_cable_assignments_by_line
from services.inspection_service import get_inspections_by_cable
from services.analysis_result_service import get_analysis_results_by_line
from services.operator_permission_service import get_operator_permissions

from utils.date_utils import to_jalali
from ui.table_utils import render_filterable_table


def format_date(value):
    """Format a date in the Jalali calendar."""
    if value is None:
        return "ثبت نشده"
    return to_jalali(value)


def collect_operator_data(operator):
    """Collect database records related to one operator."""

    lines = get_lines_by_operator(operator.id)
    inspections = {}
    analysis_results = {}
    cable_ids = set()

    for line in lines:
        assignments = get_cable_assignments_by_line(line.id)

        for assignment in assignments:
            cable_ids.add(assignment.cable_id)

            for inspection in get_inspections_by_cable(
                assignment.cable_id
            ):
                inspections[inspection.id] = {
                    "inspection": inspection,
                    "line": line,
                }

        for inspection, result, cable in get_analysis_results_by_line(
            line.id
        ):
            analysis_results[result.id] = {
                "inspection": inspection,
                "result": result,
                "cable": cable,
                "line": line,
            }

    return lines, cable_ids, inspections, analysis_results


def render_dashboard(user_role):
    """Display the dashboard according to the user's role."""

    if user_role == config.EMPLOYER_ROLE:
        render_employer_dashboard()

    elif user_role == config.OPERATOR_ROLE:
        render_operator_dashboard()


def render_employer_dashboard():
    """Display the employer dashboard using database records."""

    st.title("داشبورد کارفرما")
    st.caption("نمای کلی وضعیت سامانه بازرسی MRT")

    operators = get_all_operators()

    total_lines = 0
    all_cables = set()
    all_inspections = {}
    all_analysis_results = {}

    for operator in operators:
        lines, cable_ids, inspections, results = (
            collect_operator_data(operator)
        )

        total_lines += len(lines)
        all_cables.update(cable_ids)
        all_inspections.update(inspections)
        all_analysis_results.update(results)


    metric_cols = st.columns(4)

    metric_data = [
        ("بهره‌برداران", len(operators)),
        ("خطوط کابل", total_lines),
        ("بازرسی‌ها", len(all_inspections)),
        ("نتایج تحلیل", len(all_analysis_results)),
    ]

    for col, (label, value) in zip(metric_cols, metric_data):
        with col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        min-height: 35px;
                        gap: 5px;
                    ">
                        <span style="font-size: 14px; color: var(--text-color);">
                            {label}
                        </span>
                        <span style="
                            font-size: 22px;
                            font-weight: bold;
                            color: var(--text-color);
                        ">
                            {value}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


    st.subheader("دسترسی سریع")

    action_cols = st.columns(5)

    with action_cols[0]:
        st.button(
            "بارگذاری اطلاعات بازرسی",
            use_container_width=True,
            on_click=navigate_to_employer_page,
            args=("inspection_upload",),
        )

    with action_cols[1]:
        st.button(
            "مدیریت بهره‌برداران",
            use_container_width=True,
            on_click=navigate_to_employer_page,
            args=("operator_management",),
        )

    with action_cols[2]:
        st.button(
            "مدیریت خطوط کابل",
            use_container_width=True,
            on_click=navigate_to_employer_page,
            args=("cableway_management",),
        )

    with action_cols[3]:
        st.button(
            "مدیریت سیستم",
            use_container_width=True,
            on_click=navigate_to_employer_page,
            args=("system_management",),
        )

    with action_cols[4]:
        st.button(
            "مشاهده سیگنال",
            icon=":material/show_chart:",
            use_container_width=True,
            on_click=navigate_to_employer_page,
            args=("signal_view",),
        )

    st.divider()


    left_col, right_col = st.columns([2, 1])

    with left_col:
        st.subheader("آخرین بازرسی‌ها")

        recent_inspections = sorted(
            all_inspections.values(),
            key=lambda item: (
                item["inspection"].inspection_date is not None,
                item["inspection"].inspection_date,
            ),
            reverse=True,
        )[:5]

        rows = []

        for item in recent_inspections:
            inspection = item["inspection"]

            rows.append({
                "_date": inspection.inspection_date,
                "شناسه بازرسی": inspection.id,
                "خط کابل": item["line"].name,
                "تاریخ": format_date(inspection.inspection_date),
            })

        render_filterable_table(
            rows=rows,
            date_key="_date",
            search_keys=["شناسه بازرسی", "خط کابل"],
            key="employer_recent_inspections",
            title="فهرست آخرین بازرسی‌ها",
        )

    with right_col:
        st.subheader("وضعیت سامانه")

        st.info("منبع اطلاعات: پایگاه داده")
        st.info("وضعیت تحلیل خودکار: در حال توسعه")
        st.metric("تعداد کابل‌های ثبت‌شده", len(all_cables))


def render_operator_dashboard():
    """Display the operator dashboard using database records."""

    st.title("داشبورد بهره‌بردار")
    st.caption("نمای کلی وضعیت خطوط و بازرسی‌ها")

    operators = get_all_operators()

    if not operators:
        st.info("هنوز هیچ بهره‌برداری ثبت نشده است.")
        return

    operator_options = {
        operator.name: operator.id
        for operator in operators
    }

    selected_name = st.selectbox(
        "انتخاب بهره‌بردار",
        options=list(operator_options.keys()),
        key="database_dashboard_operator",
    )

    operator_id = operator_options[selected_name]
    operator = next(
        item for item in operators if item.id == operator_id
    )

    permissions = get_operator_permissions(operator_id)

    lines, cable_ids, inspections, analysis_results = (
        collect_operator_data(operator)
    )

    if not permissions["view_line_information"]:
        st.warning("دسترسی به اطلاعات خطوط کابل برای شما فعال نیست.")
        return

    visible_inspections = (
        inspections
        if permissions["view_inspection_history"]
        else {}
    )

    visible_results = (
        analysis_results
        if permissions["view_analysis_results"]
        else {}
    )

    st.divider()

    metric_cols = st.columns(4)

    metric_data = [
        ("خطوط کابل", len(lines)),
        ("کابل‌های ثبت‌شده", len(cable_ids)),
        ("بازرسی‌ها", len(visible_inspections)),
        ("نتایج تحلیل", len(visible_results)),
    ]

    for col, (label, value) in zip(metric_cols, metric_data):
        with col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="
                        display: flex;
                        align-items: center;
                        justify-content: space-between;
                        min-height: 35px;
                        gap: 5px;
                    ">
                        <span style="
                            font-size: 14px;
                            color: #333333;
                        ">
                            {label}
                        </span>
                        <span style="
                            font-size: 22px;
                            font-weight: bold;
                            color: #333333;
                        ">
                            {value}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.subheader("دسترسی سریع")

    if st.button(
        "مشاهده اطلاعات خطوط کابل",
        use_container_width=True,
        on_click=navigate_to_cableway_information,
    ):
        pass

    tab_labels = []

    if permissions["view_inspection_history"]:
        tab_labels.append("آخرین بازرسی‌ها")

    if permissions["view_analysis_results"]:
        tab_labels.append("آخرین نتایج تحلیل")

    if not tab_labels:
        return

    tabs = st.tabs(tab_labels)
    tab_index = 0

    if permissions["view_inspection_history"]:
        with tabs[tab_index]:
            recent_inspections = sorted(
                visible_inspections.values(),
                key=lambda item: (
                    item["inspection"].inspection_date is not None,
                    item["inspection"].inspection_date,
                ),
                reverse=True,
            )[:5]

            inspection_rows = []

            for item in recent_inspections:
                inspection = item["inspection"]

                inspection_rows.append({
                    "_date": inspection.inspection_date,
                    "شناسه بازرسی": inspection.id,
                    "خط کابل": item["line"].name,
                    "تاریخ": format_date(inspection.inspection_date),
                })

            render_filterable_table(
                rows=inspection_rows,
                date_key="_date",
                search_keys=["شناسه بازرسی", "خط کابل"],
                key=f"dashboard_inspections_{operator_id}",
                title="فهرست آخرین بازرسی‌ها",
            )

        tab_index += 1

    if permissions["view_analysis_results"]:
        with tabs[tab_index]:
            recent_results = sorted(
                visible_results.values(),
                key=lambda item: (
                    item["inspection"].inspection_date is not None,
                    item["inspection"].inspection_date,
                ),
                reverse=True,
            )[:5]

            result_rows = []

            for item in recent_results:
                inspection = item["inspection"]
                result = item["result"]
                cable = item["cable"]

                result_rows.append({
                    "_date": inspection.inspection_date,
                    "شناسه بازرسی": inspection.id,
                    "خط کابل": item["line"].name,
                    "تاریخ": format_date(inspection.inspection_date),
                    "بیشترین LMA": (
                        f"{result.max_lma:.2f}%"
                        if result.max_lma is not None
                        else "ثبت نشده"
                    ),
                    "وضعیت کابل": result.cable_status or "ثبت نشده",
                    "کابل": (
                        cable.designation
                        if cable and cable.designation
                        else "بدون عنوان"
                    ),
                })

            render_filterable_table(
                rows=result_rows,
                date_key="_date",
                search_keys=["شناسه بازرسی", "خط کابل"],
                key=f"dashboard_analysis_{operator_id}",
                title="فهرست آخرین نتایج تحلیل",
            )



def navigate_to_cableway_information():
    st.session_state[
        f"navigation_page_{config.OPERATOR_ROLE}"
    ] = "cableway_information"


def navigate_to_employer_page(page):
    st.session_state[
        f"navigation_page_{config.EMPLOYER_ROLE}"
    ] = page
