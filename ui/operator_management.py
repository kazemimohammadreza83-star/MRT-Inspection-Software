
import streamlit as st

import config
from services.operator_service import (
    create_operator,
    get_all_operators,
    get_operator,
    update_operator,
    delete_operator,
)
from ui.layout import navigate_to_dashboard
from services.operator_permission_service import (
    get_operator_permissions,
    update_operator_permissions,
)


OPERATOR_TYPES = {
    "company": "شرکت",
    "person": "شخص حقیقی",
}


def render_operator_management():
    """Display and manage operators stored in the database."""

    selected_operator_id = st.session_state.get("selected_operator_id")

    if selected_operator_id:
        render_operator_details(selected_operator_id)
        return

    st.title("مدیریت و نظارت بر بهره‌برداران")
    st.caption("مشاهده و مدیریت اطلاعات بهره‌برداران سامانه")

    if "operator_success_message" in st.session_state:
        st.success(st.session_state.pop("operator_success_message"))

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    with st.expander("افزودن بهره‌بردار جدید"):
        with st.form("add_operator_form"):
            name = st.text_input("نام بهره‌بردار")

            operator_type = st.selectbox(
                "نوع بهره‌بردار",
                options=list(OPERATOR_TYPES),
                format_func=lambda value: OPERATOR_TYPES[value],
            )

            contact_person = st.text_input("مسئول تماس")
            phone = st.text_input("شماره تماس")
            address = st.text_area("آدرس")

            submitted = st.form_submit_button(
                "ثبت بهره‌بردار",
                use_container_width=True,
            )

            if submitted:
                try:
                    operator_id = create_operator(
                        name=name,
                        operator_type=operator_type,
                        contact_person=contact_person,
                        phone=phone,
                        address=address,
                    )

                    st.session_state["operator_success_message"] = (
                        "بهره‌بردار با موفقیت ثبت شد."
                    )
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    operators = get_all_operators()

    filter_col1, filter_col2 = st.columns([2, 1])

    with filter_col1:
        search_query = st.text_input(
            "جست‌وجو",
            placeholder="نام یا مسئول تماس...",
            key="operator_search",
        )

    with filter_col2:
        type_filter = st.selectbox(
            "نوع بهره‌بردار",
            options=["همه", *OPERATOR_TYPES.keys()],
            format_func=lambda value: (
                "همه" if value == "همه" else OPERATOR_TYPES[value]
            ),
        )

    query = search_query.strip().casefold()

    filtered_operators = [
        operator
        for operator in operators
        if (
            query in operator.name.casefold()
            or query in (operator.contact_person or "").casefold()
        )
        and (
            type_filter == "همه"
            or operator.operator_type == type_filter
        )
    ]

    st.divider()
    st.subheader(f"بهره‌برداران ({len(filtered_operators)})")

    if not filtered_operators:
        st.info("بهره‌برداری برای نمایش وجود ندارد.")
        return

    page_size = 9
    total_pages = max(
        1,
        (len(filtered_operators) + page_size - 1) // page_size,
    )

    current_page = st.session_state.get("operator_page", 1)

    if current_page > total_pages:
        current_page = 1
        st.session_state["operator_page"] = 1

    start_index = (current_page - 1) * page_size
    page_operators = filtered_operators[
        start_index:start_index + page_size
    ]

    for row_start in range(0, len(page_operators), 3):
        columns = st.columns(3)

        row_operators = page_operators[row_start:row_start + 3]

        for column, operator in zip(columns, row_operators):
            with column:
                with st.container(border=True):
                    st.markdown("### 🏭")
                    st.markdown(f"**{operator.name}**")

                    st.caption(
                        OPERATOR_TYPES.get(
                            operator.operator_type,
                            operator.operator_type,
                        )
                    )

                    st.caption(
                        f"مسئول تماس: {operator.contact_person or 'ثبت نشده'}"
                    )

                    st.caption(
                        f"تلفن: {operator.phone or 'ثبت نشده'}"
                    )

                    if st.button(
                        "مشاهده و ویرایش",
                        key=f"details_{operator.id}",
                        use_container_width=True,
                    ):
                        st.session_state["selected_operator_id"] = (
                            operator.id
                        )
                        st.rerun()

    if total_pages > 1:
        st.divider()

        page_col1, page_col2, page_col3 = st.columns([1, 2, 1])

        with page_col1:
            if st.button(
                "صفحه قبلی",
                disabled=current_page == 1,
                use_container_width=True,
            ):
                st.session_state["operator_page"] = current_page - 1
                st.rerun()

        with page_col2:
            st.markdown(
                f"<div style='text-align:center; padding-top:8px;'>"
                f"صفحه {current_page} از {total_pages}"
                f"</div>",
                unsafe_allow_html=True,
            )

        with page_col3:
            if st.button(
                "صفحه بعدی",
                disabled=current_page == total_pages,
                use_container_width=True,
            ):
                st.session_state["operator_page"] = current_page + 1
                st.rerun()



def render_operator_details(operator_id):
    """Display operator information and manage access permissions."""

    operator = get_operator(operator_id)

    if operator is None:
        st.error("بهره‌بردار موردنظر پیدا نشد.")
        return

    if st.button("← بازگشت به فهرست بهره‌برداران"):
        st.session_state.pop("selected_operator_id", None)
        st.rerun()

    st.title(operator.name)
    st.caption(f"شناسه بهره‌بردار: {operator.id}")

    tab_info, tab_permissions = st.tabs(
        ["اطلاعات و ویرایش", "سطح دسترسی"]
    )

    with tab_info:

        st.subheader("ویرایش اطلاعات بهره‌بردار")

        with st.form("edit_operator_form"):
            name = st.text_input(
                "نام بهره‌بردار",
                value=operator.name,
            )

            current_type = (
                operator.operator_type
                if operator.operator_type in OPERATOR_TYPES
                else "company"
            )

            operator_type = st.selectbox(
                "نوع بهره‌بردار",
                options=list(OPERATOR_TYPES),
                index=list(OPERATOR_TYPES).index(current_type),
                format_func=lambda value: OPERATOR_TYPES[value],
            )

            contact_person = st.text_input(
                "مسئول تماس",
                value=operator.contact_person or "",
            )

            phone = st.text_input(
                "شماره تماس",
                value=operator.phone or "",
            )

            address = st.text_area(
                "آدرس",
                value=operator.address or "",
            )

            submitted = st.form_submit_button(
                "ذخیره تغییرات",
                use_container_width=True,
            )

            if submitted:
                try:
                    update_operator(
                        operator_id=operator.id,
                        name=name,
                        operator_type=operator_type,
                        contact_person=contact_person,
                        phone=phone,
                        address=address,
                    )

                    st.success("اطلاعات با موفقیت به‌روزرسانی شد.")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

        st.divider()
        st.subheader("حذف بهره‌بردار")

        confirm_delete = st.checkbox(
            "از حذف این بهره‌بردار اطمینان دارم.",
            key=f"confirm_delete_{operator.id}",
        )

        if st.button(
            "حذف بهره‌بردار",
            type="secondary",
            disabled=not confirm_delete,
            use_container_width=True,
        ):
            try:
                delete_operator(operator.id)

                st.session_state.pop("selected_operator_id", None)
                st.success("بهره‌بردار حذف شد.")
                st.rerun()

            except ValueError as error:
                st.error(str(error))

    with tab_permissions:

        if "permission_success_message" in st.session_state:
            st.success(
                st.session_state.pop("permission_success_message")
            )

        st.subheader("مدیریت دسترسی‌های بهره‌بردار")
        st.caption(
            "مشخص کنید بهره‌بردار به کدام اطلاعات دسترسی داشته باشد."
        )

        permissions = get_operator_permissions(operator.id)

        permission_labels = {
            "view_line_information": "مشاهده اطلاعات خطوط کابل",
            "view_cable_information": "مشاهده مشخصات کابل‌ها",
            "view_inspection_history": "مشاهده سوابق بازرسی",
            "view_analysis_results": "مشاهده نتایج تحلیل",
            "view_analysis_charts": "مشاهده نمودارهای تحلیل",
            "view_trends": "مشاهده آمار و روند تغییرات",
            "view_pdf_reports": "مشاهده گزارش‌های PDF",
        }

        with st.form("operator_permissions_form"):

            updated_permissions = {}

            for field, label in permission_labels.items():
                updated_permissions[field] = st.toggle(
                    label,
                    value=permissions[field],
                    key=f"{field}_{operator.id}",
                )

            save_permissions = st.form_submit_button(
                "ذخیره سطح دسترسی",
                use_container_width=True,
            )

            if save_permissions:
                try:
                    update_operator_permissions(
                        operator_id=operator.id,
                        permissions_data=updated_permissions,
                    )

                    st.session_state["permission_success_message"] = (
                        "سطح دسترسی با موفقیت ذخیره شد."
                    )
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

                except ValueError as error:
                    st.error(str(error))
