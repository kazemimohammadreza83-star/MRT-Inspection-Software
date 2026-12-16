
import streamlit as st

import config
from services.operator_service import (
    create_operator,
    get_all_operators,
    get_operator,
    update_operator,
    delete_operator,
    save_operator_photo,
    update_operator_photo,
)
from ui.layout import navigate_to_dashboard
from services.operator_permission_service import (
    get_operator_permissions,
    update_operator_permissions,

)

from data.iran_locations import load_iran_locations

from pathlib import Path
from PIL import Image



PROVINCES, CITIES_BY_PROVINCE = load_iran_locations()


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

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    with st.expander("افزودن بهره‌بردار جدید", expanded=False):

        name = st.text_input(
            "نام بهره‌بردار",
            key="add_operator_name",
        )

        operator_type = st.selectbox(
            "نوع بهره‌بردار",
            options=list(OPERATOR_TYPES),
            format_func=lambda value: OPERATOR_TYPES[value],
            key="add_operator_type",
        )

        contact_person = st.text_input(
            "مسئول تماس",
            key="add_operator_contact",
        )

        phone = st.text_input(
            "شماره تماس",
            key="add_operator_phone",
        )

        province_id = st.selectbox(
            "استان",
            options=sorted(
                PROVINCES.keys(),
                key=lambda value: PROVINCES[value],
            ),
            format_func=lambda value: PROVINCES[value],
            index=None,
            placeholder="استان را جست‌وجو و انتخاب کنید",
            key="add_operator_province",
        )

        city = None

        if province_id is not None:
            city_options = CITIES_BY_PROVINCE.get(
                str(province_id), []
            )

            city = st.selectbox(
                "شهر",
                options=city_options,
                index=None,
                placeholder="شهر را جست‌وجو و انتخاب کنید",
                key=f"add_operator_city_{province_id}",
            )

        detailed_address = st.text_area(
            "آدرس دقیق (اختیاری)",
            placeholder="خیابان، کوچه، پلاک و کدپستی...",
            key="add_operator_detailed_address",
        )

        submitted = st.button(
            "ثبت بهره‌بردار",
            width="stretch",
            key="submit_add_operator",
        )

        if submitted:
            try:
                if province_id is None:
                    raise ValueError("لطفاً استان را انتخاب کنید.")

                if city is None:
                    raise ValueError("لطفاً شهر را انتخاب کنید.")

                address_parts = [
                    PROVINCES[province_id],
                    city,
                ]

                if detailed_address.strip():
                    address_parts.append(
                        detailed_address.strip()
                    )

                address = "، ".join(address_parts)

                create_operator(
                    name=name,
                    operator_type=operator_type,
                    contact_person=contact_person,
                    phone=phone,
                    address=address,
                )

                st.session_state["add_operator_form_message"] = (
                    "success",
                    "بهره‌بردار با موفقیت ثبت شد.",
                )

                st.rerun()

            except ValueError as error:
                st.session_state["add_operator_form_message"] = (
                    "error",
                    str(error),
                )

    if st.session_state.get("add_operator_form_message"):
        message_type, message_text = st.session_state[
            "add_operator_form_message"
        ]

        if message_type == "success":
            st.success(message_text)
        else:
            st.error(message_text)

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

    if not filtered_operators:
        st.info("بهره‌برداری برای نمایش وجود ندارد.")
        return

    # Pagination: display only three operators per page.
    page_size = 3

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

    # Display one row containing up to three operator cards.
    columns = st.columns(3)

    for column, operator in zip(columns, page_operators):
        with column:
            with st.container(border=True):
                st.markdown(f"**🏭 {operator.name}**")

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
                    width="stretch",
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
                width="stretch",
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
                width="stretch",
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

        with st.expander("ویرایش اطلاعات بهره‌بردار", expanded=False):

        # تمام کدهای فعلی بخش ویرایش اطلاعات اینجا قرار می‌گیرند

            st.subheader("ویرایش اطلاعات بهره‌بردار")

            # Extract existing province, city and detailed address.
            address_parts = [
                part.strip()
                for part in (operator.address or "").split("،")
            ]

            current_province_id = next(
                (
                    province_id
                    for province_id, province_name in PROVINCES.items()
                    if address_parts and address_parts[0] == province_name
                ),
                None,
            )

            current_city = None
            current_detail = ""

            if current_province_id is not None:
                available_cities = CITIES_BY_PROVINCE.get(
                    str(current_province_id), []
                )

                if len(address_parts) > 1 and address_parts[1] in available_cities:
                    current_city = address_parts[1]
                    current_detail = "، ".join(address_parts[2:])
                else:
                    current_detail = "، ".join(address_parts[1:])

            # Initialize edit widgets with existing database values.
            province_key = f"edit_operator_province_{operator.id}"

            if province_key not in st.session_state:
                st.session_state[province_key] = current_province_id

            name = st.text_input(
                "نام بهره‌بردار",
                value=operator.name,
                key=f"edit_operator_name_{operator.id}",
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
                key=f"edit_operator_type_{operator.id}",
            )

            contact_person = st.text_input(
                "مسئول تماس",
                value=operator.contact_person or "",
                key=f"edit_operator_contact_{operator.id}",
            )

            phone = st.text_input(
                "شماره تماس",
                value=operator.phone or "",
                key=f"edit_operator_phone_{operator.id}",
            )

            province_id = st.selectbox(
                "استان",
                options=sorted(
                    PROVINCES.keys(),
                    key=lambda value: PROVINCES[value],
                ),
                format_func=lambda value: PROVINCES[value],
                index=None,
                placeholder="استان را جست‌وجو و انتخاب کنید",
                key=province_key,
            )

            city = None

            if province_id is not None:
                city_options = CITIES_BY_PROVINCE.get(
                    str(province_id), []
                )

                city_key = f"edit_operator_city_{operator.id}_{province_id}"

                if city_key not in st.session_state:
                    if province_id == current_province_id:
                        st.session_state[city_key] = current_city
                    else:
                        st.session_state[city_key] = None

                city = st.selectbox(
                    "شهر",
                    options=city_options,
                    index=None,
                    placeholder="شهر را جست‌وجو و انتخاب کنید",
                    key=city_key,
                )

            detailed_address = st.text_area(
                "آدرس دقیق (اختیاری)",
                value=current_detail,
                key=f"edit_operator_address_{operator.id}",
            )

            submitted = st.button(
                "ذخیره تغییرات",
                width="stretch",
                key=f"save_operator_{operator.id}",
            )

            if submitted:
                try:
                    if province_id is None:
                        raise ValueError("لطفاً استان را انتخاب کنید.")

                    if city is None:
                        raise ValueError("لطفاً شهر را انتخاب کنید.")

                    address_parts = [
                        PROVINCES[province_id],
                        city,
                    ]

                    if detailed_address.strip():
                        address_parts.append(
                            detailed_address.strip()
                        )

                    address = "، ".join(address_parts)

                    update_operator(
                        operator_id=operator.id,
                        name=name,
                        operator_type=operator_type,
                        contact_person=contact_person,
                        phone=phone,
                        address=address,
                    )

                    st.session_state[
                        f"edit_operator_message_{operator.id}"
                    ] = (
                        "success",
                        "اطلاعات بهره‌بردار با موفقیت به‌روزرسانی شد.",
                    )

                    st.rerun()

                except ValueError as error:
                    st.session_state[
                        f"edit_operator_message_{operator.id}"
                    ] = ("error", str(error))

            message = st.session_state.get(
                f"edit_operator_message_{operator.id}"
            )

            if message:
                message_type, message_text = message

                if message_type == "success":
                    st.success(message_text)

                else:
                    st.error(message_text)

        st.divider()

        with st.expander("مدیریت عکس بهره‌بردار", expanded=False):

            photo_message = st.session_state.pop(
                f"operator_photo_message_{operator.id}",
                None,
            )

            if photo_message:
                message_type, message_text = photo_message

                if message_type == "success":
                    st.success(message_text)
                else:
                    st.error(message_text)

            if operator.photo_path and Path(operator.photo_path).exists():
                st.image(
                    operator.photo_path,
                    caption="عکس فعلی بهره‌بردار",
                    width=250,
                )
            else:
                st.info("هنوز عکسی برای این بهره‌بردار ثبت نشده است.")

            uploaded_photo = st.file_uploader(
                "انتخاب عکس بهره‌بردار",
                type=["jpg", "jpeg", "png", "webp"],
                key=f"operator_photo_{operator.id}",
            )

            if st.button(
                "ذخیره عکس",
                key=f"save_operator_photo_{operator.id}",
                disabled=uploaded_photo is None,
                width="stretch",
            ):
                try:
                    photo_path = save_operator_photo(
                        operator.id,
                        uploaded_photo,
                    )

                    update_operator_photo(
                        operator.id,
                        photo_path,
                    )

                    st.session_state[f"operator_photo_message_{operator.id}"] = (
                        "success",
                        "عکس بهره‌بردار با موفقیت ذخیره شد.",
                    )
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

            if operator.photo_path and Path(operator.photo_path).exists():

                if st.button(
                    "حذف عکس",
                    key=f"delete_operator_photo_{operator.id}",
                    width="stretch",
                ):
                    Path(operator.photo_path).unlink(missing_ok=True)

                    update_operator_photo(operator.id, None)

                    st.session_state[f"operator_photo_message_{operator.id}"] = (
                        "success",
                        "عکس بهره‌بردار با موفقیت حذف شد.",
                    )
                    st.rerun()

        with st.expander("حذف بهره‌بردار", expanded=False):

        # تمام کدهای فعلی بخش حذف اینجا قرار می‌گیرند

            st.subheader("حذف بهره‌بردار")

            confirm_delete = st.checkbox(
                "از حذف این بهره‌بردار اطمینان دارم.",
                key=f"confirm_delete_{operator.id}",
            )

            if st.button(
                "حذف بهره‌بردار",
                type="secondary",
                disabled=not confirm_delete,
                width="stretch",
                key=f"delete_operator_{operator.id}",
            ):
                try:
                    delete_operator(operator.id)

                    st.session_state.pop("selected_operator_id", None)
                    st.success("بهره‌بردار حذف شد.")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    with tab_permissions:

        with st.expander("مدیریت دسترسی‌های بهره‌بردار", expanded=False):

            if "permission_success_message" in st.session_state:
                st.success(
                    st.session_state.pop("permission_success_message")
                )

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
                    width="stretch",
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

