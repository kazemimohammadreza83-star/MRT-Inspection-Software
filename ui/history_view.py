
import streamlit as st
import pandas as pd

from data.sample_data import SAMPLE_INSPECTIONS


def render_history_page():
    """
    Display the inspection history page.

    Allows users to browse, search, and filter
    previously recorded inspections.

    Currently uses demonstration data.
    """

    # ==========================================
    # Page Introduction
    # ==========================================

    st.header("Inspection History")

    st.write(
        "Browse and review previously recorded "
        "MRT inspection sessions."
    )

    st.caption(
        "The records displayed on this page are "
        "demonstration data."
    )

    st.divider()

    # ==========================================
    # Prepare Inspection Data
    # ==========================================

    inspection_df = pd.DataFrame(SAMPLE_INSPECTIONS)

    # ==========================================
    # Inspection Summary
    # ==========================================

    st.subheader("Inspection Summary")

    total_inspections = len(inspection_df)

    completed_inspections = len(
        inspection_df[
            inspection_df["status"] == "Completed"
        ]
    )

    pending_inspections = len(
        inspection_df[
            inspection_df["status"] == "Pending"
        ]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Total Inspections",
            value=total_inspections
        )

    with col2:
        st.metric(
            label="Completed Inspections",
            value=completed_inspections
        )

    with col3:
        st.metric(
            label="Pending Inspections",
            value=pending_inspections
        )

    st.divider()

    # ==========================================
    # Search and Filter
    # ==========================================

    st.subheader("Search and Filter")

    filter_col1, filter_col2 = st.columns(2)

    # with filter_col1:
    #     search_query = st.text_input(
    #         label="Search by Inspection or Rope ID",
    #         placeholder="Enter an inspection ID or rope ID"
    #
    #     )
    #
    # with filter_col2:
    #     status_options = ["All"] + sorted(
    #         inspection_df["status"].dropna().unique().tolist()
    #     )
    #
    #     selected_status = st.selectbox(
    #         label="Filter by Status",
    #         options=status_options
    #     )



    st.markdown(
        """
        <style>
        div[data-testid="stTextInput"] label,
        div[data-testid="stSelectbox"] label {
            color: #1E88E5 !important;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with filter_col1:
        search_query = st.text_input(
            label="Search by Inspection or Rope ID",
            placeholder="Enter an inspection ID or rope ID",
        )

    with filter_col2:
        status_options = ["All"] + sorted(
            inspection_df["status"].dropna().unique().tolist()
        )

        selected_status = st.selectbox(
            label="Filter by Status",
            options=status_options,
        )



    # Apply filters
    filtered_df = inspection_df.copy()

    if search_query:
        search_mask = (
            filtered_df["inspection_id"]
            .astype(str)
            .str.contains(search_query, case=False, na=False)
            |
            filtered_df["rope_id"]
            .astype(str)
            .str.contains(search_query, case=False, na=False)
        )

        filtered_df = filtered_df[search_mask]

    if selected_status != "All":
        filtered_df = filtered_df[
            filtered_df["status"] == selected_status
        ]

    st.divider()

    # ==========================================
    # Inspection Records
    # ==========================================

    st.subheader("Inspection Records")

    st.caption(
        f"Number of matching records: {len(filtered_df)}"
    )

    if not filtered_df.empty:

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "No inspection records match the selected filters."
        )

    st.divider()

    # ==========================================
    # Inspection Details
    # ==========================================

    st.subheader("Inspection Details")

    if not filtered_df.empty:

        inspection_ids = filtered_df[
            "inspection_id"
        ].tolist()

        selected_inspection_id = st.selectbox(
            label="Select an Inspection",
            options=inspection_ids
        )

        selected_record = filtered_df[
            filtered_df["inspection_id"]
            == selected_inspection_id
        ].iloc[0]

        detail_col1, detail_col2 = st.columns(2)

        with detail_col1:
            st.write("**Inspection ID**")
            st.write("**Rope ID**")
            st.write("**Inspection Date**")
            st.write("**Inspection Status**")


        with detail_col2:
            st.write(selected_record["inspection_id"])
            st.write(selected_record["rope_id"])
            st.write(selected_record["inspection_date"])
            st.write(selected_record["status"])

    else:

        st.info(
            "Inspection details are unavailable "
            "because no matching records were found."
        )

    st.caption(
        "All displayed records are sample records "
        "and do not represent actual inspections."
    )

