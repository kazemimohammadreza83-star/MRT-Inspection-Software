
import streamlit as st

from utils.jalali_calendar import jalali_date_picker
from utils.date_utils import to_jalali

st.set_page_config(
    page_title="Jalali Calendar Test",
    layout="centered",
)

st.title("آزمایش تقویم شمسی")

selected_date = jalali_date_picker(
    label="تاریخ بازرسی",
    key="inspection_date",
)

if selected_date:
    st.success(
        f"تاریخ انتخاب‌شده: {to_jalali(selected_date)}"
    )

    st.write("مقدار میلادی:", selected_date)
else:
    st.info("هنوز تاریخی انتخاب نشده است.")
