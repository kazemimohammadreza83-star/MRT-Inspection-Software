
import streamlit as st
import config
from ui.layout import navigate_to_dashboard


def render_system_management():
    """Display the system management interface."""

    st.title("مدیریت سیستم")
    st.caption("تنظیمات و مدیریت بخش‌های مختلف سامانه MRT")

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    general_tab, accounts_tab, storage_tab, analysis_tab = st.tabs(
        [
            "تنظیمات عمومی",
            "مدیریت حساب‌ها",
            "ذخیره‌سازی و پشتیبان‌گیری",
            "تنظیمات تحلیل",
        ]
    )

    with general_tab:
        st.subheader("تنظیمات عمومی")
        st.text_input("نام سامانه", value="MRT Inspection Software")
        st.text_input("نسخه نرم‌افزار", value="1.0.0", disabled=True)
        # st.selectbox("زبان پیش‌فرض", ["فارسی", "English"])
        # st.selectbox("قالب تاریخ", ["شمسی", "میلادی"])
        st.text_input(
            "زبان فعلی سامانه",
            value="فارسی",
            disabled=True,
        )

        st.text_input(
            "قالب تاریخ فعلی",
            value="شمسی",
            disabled=True,
        )

        st.info(
            "امکان تغییر زبان و قالب تاریخ در نسخه‌های بعدی فعال خواهد شد."
        )

    with accounts_tab:
        st.subheader("مدیریت حساب‌ها")
        st.info("مدیریت حساب کارفرما و بهره‌برداران در این بخش پیاده‌سازی خواهد شد.")

    with storage_tab:
        st.subheader("ذخیره‌سازی و پشتیبان‌گیری")
        st.info("تنظیم محل ذخیره‌سازی و مدیریت نسخه‌های پشتیبان در این بخش قرار می‌گیرد.")

    with analysis_tab:
        st.subheader("تنظیمات تحلیل")
        st.info("تنظیم الگوریتم‌ها و پارامترهای پردازش سیگنال در این بخش پیاده‌سازی خواهد شد.")
