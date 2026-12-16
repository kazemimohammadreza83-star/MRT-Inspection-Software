
import streamlit as st
import config

from data.sample_data import SAMPLE_SIGNAL_DATA
from visualization.plots import create_signal_plot
from ui.layout import navigate_to_dashboard


def render_signal_view():
    """Display the interactive signal viewer page."""

    st.title("مشاهده سیگنال")
    st.caption("بررسی و مشاهده سیگنال‌های حاصل از بازرسی MRT")

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )

    signal_values = SAMPLE_SIGNAL_DATA["signal"]
    x_values = SAMPLE_SIGNAL_DATA["position"]

    if not signal_values:
        st.warning("داده‌ای برای نمایش سیگنال وجود ندارد.")
        return

    st.markdown(
        """
        <style>
        div[data-testid="stMetric"] {
            padding: 5px 10px;
            min-height: 65px;
        }

        div[data-testid="stMetricLabel"] {
            font-size: 12px;
        }

        div[data-testid="stMetricValue"] {
            font-size: 20px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    # Signal information
    show_information = st.checkbox(
        "نمایش اطلاعات سیگنال",
        value=True,
    )

    if show_information:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "تعداد نمونه‌ها",
                f"{len(signal_values):,}",
            )

        with col2:
            st.metric(
                "بیشینه دامنه",
                f"{max(signal_values):.4f}",
            )

        with col3:
            st.metric(
                "کمینه دامنه",
                f"{min(signal_values):.4f}",
            )

    # st.divider()

    # Signal visualization
    st.subheader("نمودار سیگنال")

    fig = create_signal_plot(
        x_values=x_values,
        signal_values=signal_values,
        title="سیگنال نمونه MRT",
    )

    fig.update_layout(height=300)
    fig.update_layout(width=200)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displaylogo": False,
        },
    )

    st.caption(
        "این نمودار از داده‌های نمونه استفاده می‌کند "
        "و نمایانگر اندازه‌گیری واقعی MRT نیست."
    )
