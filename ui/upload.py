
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
    st.header("Data Upload")

    st.write(
        "Upload an inspection file to begin working "
        "with MRT data."
    )

    st.button(
        "بازگشت به داشبورد",
        on_click=navigate_to_dashboard,
        args=(config.EMPLOYER_ROLE,),
        icon=":material/home:",
    )
    
    st.divider()

    # File upload section
    st.subheader("Select Inspection File")

    uploaded_file = st.file_uploader(
        label="Choose an inspection file",
        help="Select a file from your computer."
    )

    # Display uploaded file information
    if uploaded_file is not None:

        st.success("File selected successfully.")

        st.subheader("File Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="File Name",
                value=uploaded_file.name
            )

        with col2:
            st.metric(
                label="File Type",
                value=uploaded_file.type or "Unknown"
            )

        with col3:
            file_size_kb = uploaded_file.size / 1024

            st.metric(
                label="File Size",
                value=f"{file_size_kb:.2f} KB"
            )

        st.divider()

        st.info(
            "The file has been selected successfully. "
            "Data validation and processing will be "
            "implemented in a future stage."
        )

    else:

        st.info(
            "No file selected. Please choose an inspection "
            "file to continue."
        )
