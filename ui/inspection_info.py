
import streamlit as st
import pandas as pd

from data.sample_data import SAMPLE_INSPECTIONS


def render_inspection_info_page():
    """
    Display detailed information about a selected inspection.

    Allows users to select an inspection record
    and review its available information.

    Currently uses demonstration data.
    """

    # ==========================================
    # Page Introduction
    # ==========================================

    st.header("Inspection Information")

    st.write(
        "View detailed information about "
        "a selected MRT inspection."
    )

    st.caption(
        "The information displayed on this page "
        "is based on demonstration records."
    )

    st.divider()

    # ==========================================
    # Prepare Inspection Data
    # ==========================================

    inspection_df = pd.DataFrame(SAMPLE_INSPECTIONS)

    if inspection_df.empty:

        st.warning(
            "No inspection records are currently available."
        )

        return

    # ==========================================
    # Inspection Selection
    # ==========================================

    st.subheader("Select Inspection")

    inspection_ids = inspection_df[
        "inspection_id"
    ].dropna().tolist()

    if not inspection_ids:

        st.warning(
            "No valid inspection IDs are available."
        )

        return

    selected_inspection_id = st.selectbox(
        label="Inspection ID",
        options=inspection_ids
    )

    selected_record = inspection_df[
        inspection_df["inspection_id"]
        == selected_inspection_id
    ].iloc[0]

    st.divider()

    # ==========================================
    # General Inspection Information
    # ==========================================

    st.subheader("General Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Inspection ID**")

        st.write(selected_record["inspection_id"])

        st.write("**Inspection Date**")

        st.write(selected_record["inspection_date"])

    with col2:

        st.write("**Inspection Status**")

        st.write(selected_record["status"])

        st.write("**Rope ID**")

        st.write(selected_record["rope_id"])

    st.divider()

    # ==========================================
    # Rope Information
    # ==========================================

    st.subheader("Rope Information")

    st.write(
        "The following information identifies "
        "the rope associated with this inspection."
    )

    st.metric(
        label="Rope ID",
        value=selected_record["rope_id"]
    )

    st.info(
        "Additional rope specifications, such as "
        "diameter, construction, material, and length, "
        "will be displayed when verified data becomes available."
    )

    st.divider()

    # ==========================================
    # Inspection Status
    # ==========================================

    st.subheader("Inspection Status")

    inspection_status = selected_record["status"]

    if inspection_status == "Completed":

        st.success(
            "This inspection is marked as completed."
        )

    elif inspection_status == "Pending":

        st.warning(
            "This inspection is marked as pending."
        )

    else:

        st.info(
            f"Inspection status: {inspection_status}"
        )

    st.divider()

    # ==========================================
    # Additional Information
    # ==========================================

    st.subheader("Additional Information")

    st.write(
        "No additional inspection information "
        "has been provided in the current demonstration dataset."
    )

    st.caption(
        "This page currently displays only available sample "
        "metadata. No actual MRT signal analysis is performed."
    )
