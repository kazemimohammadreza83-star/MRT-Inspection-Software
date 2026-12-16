
import streamlit as st

from ui.layout import navigate_to_dashboard
import config


def render_upload_page():
    """
    Display the data upload page.

    Allows users to select an inspection file
    and view its basic information.

    No data processing is performed at this stage.
    """

    # Page introduction
    st.header("بارگذاری فایل")

    st.write(
        "برای شروع کار با داده‌های MRT، فایل بازرسی موردنظر را بارگذاری کنید."
    )

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    st.divider()

    # File upload section
    st.subheader("انتخاب فایل بازرسی")

    uploaded_file = st.file_uploader(
        label="انتخاب فایل از رایانه",
        help="فایل بازرسی موردنظر را از رایانه خود انتخاب کنید."
    )

    # Display uploaded file information
    if uploaded_file is not None:

        st.success("فایل با موفقیت انتخاب شد.")

        st.subheader("اطلاعات فایل")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="نام فایل",
                value=uploaded_file.name
            )

        with col2:
            st.metric(
                label="نوع فایل",
                value=uploaded_file.type or "نامشخص"
            )

        with col3:
            file_size_kb = uploaded_file.size / 1024

            st.metric(
                label="حجم فایل",
                value=f"{file_size_kb:.2f} کیلوبایت"
            )

        st.divider()

        st.info(
            "فایل با موفقیت انتخاب شد. "
            "اعتبارسنجی و پردازش داده‌ها در مراحل بعدی پیاده‌سازی خواهد شد."
        )

    else:

        st.info(
            "هنوز فایلی انتخاب نشده است. "
            "لطفاً برای ادامه، فایل بازرسی موردنظر را انتخاب کنید."
        )

