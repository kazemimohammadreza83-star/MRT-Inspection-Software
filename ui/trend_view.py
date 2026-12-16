
import streamlit as st
import pandas as pd

from data.sample_data import SAMPLE_INSPECTIONS


# ==========================================
# Sample Trend Data
# ==========================================

SAMPLE_TREND_DATA = {
    "inspection_date": [
        "2026-07-10",
        "2026-08-12",
        "2026-09-08",
        "2026-10-15",
        "2026-11-20"
    ],
    "sample_index": [1, 2, 3, 4, 5],
    "sample_value": [0.32, 0.35, 0.30, 0.38, 0.36]
}


def render_trend_page():
    """
    Display the trend analysis page.

    This page demonstrates how inspection trends
    may be visualized in the future.

    All trend values are demonstration data.
    No actual MRT trend analysis is performed.
    """

    # Page introduction
    st.header("Trend Analysis")

    st.write(
        "Explore changes in inspection measurements "
        "across multiple inspection sessions."
    )

    st.caption(
        "The information displayed on this page is "
        "demonstration data and does not represent "
        "actual MRT inspection results."
    )

    st.divider()

    # Inspection selection
    st.subheader("Inspection Selection")

    rope_ids = sorted({
        inspection["rope_id"]
        for inspection in SAMPLE_INSPECTIONS
    })

    selected_rope = st.selectbox(
        label="Select Rope",
        options=rope_ids
    )

    selected_inspections = [
        inspection
        for inspection in SAMPLE_INSPECTIONS
        if inspection["rope_id"] == selected_rope
    ]

    st.write(
        f"Selected Rope: **{selected_rope}**"
    )

    st.write(
        f"Available Inspections: **{len(selected_inspections)}**"
    )

    st.divider()

    # Trend summary
    st.subheader("Trend Summary")

    col1, col2, col3 = st.columns(3)

    trend_values = SAMPLE_TREND_DATA["sample_value"]

    with col1:
        st.metric(
            label="Number of Data Points",
            value=len(trend_values)
        )

    with col2:
        st.metric(
            label="Maximum Sample Value",
            value=f"{max(trend_values):.3f}"
        )

    with col3:
        st.metric(
            label="Minimum Sample Value",
            value=f"{min(trend_values):.3f}"
        )

    st.divider()

    # Trend visualization
    st.subheader("Trend Visualization")

    trend_df = pd.DataFrame(SAMPLE_TREND_DATA)

    trend_df["inspection_date"] = pd.to_datetime(
        trend_df["inspection_date"]
    )

    st.line_chart(
        data=trend_df,
        x="inspection_date",
        y="sample_value",
        x_label="Inspection Date",
        y_label="Sample Value",
        color=["#9333EA"],
    )

    st.divider()

    # Inspection records
    st.subheader("Inspection Records")

    inspection_df = pd.DataFrame(selected_inspections)

    st.dataframe(
        inspection_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Trend values are synthetic demonstration data. "
        "Their relationship with actual MRT measurements "
        "has not been established."
    )
