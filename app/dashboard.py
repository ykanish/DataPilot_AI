
import streamlit as st
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="DataPilot AI",
    page_icon="📊",
    layout="wide"
)

# Initialize session state
if "dataset" not in st.session_state:
    st.session_state.dataset = None

# Sidebar
st.sidebar.title("🚀 DataPilot AI")
st.sidebar.caption("AI Powered Data Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Dataset",
        "AI Assistant",
        "Analysis History"
    ]
)

# Dashboard
if page == "Dashboard":

    st.title("Welcome to DataPilot AI 👋")
    st.write("Your intelligent business data analytics platform.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Datasets", "0")

    with col2:
        st.metric("Analyses", "0")

    with col3:
        st.metric("AI Queries", "0")

    st.divider()

    st.subheader("Getting Started")

    st.info(
        "Upload your first dataset to start exploring "
        "your business data."
    )

    if st.button("Upload Dataset"):
        st.session_state.current_page = "Upload Dataset"
        st.rerun()

# Upload Dataset
elif page == "Upload Dataset":

    st.title("Upload Your Dataset")

    st.write(
        "Upload CSV or Excel files to begin your analysis."
    )

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx"]
    )

    if uploaded_file:

        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.session_state.dataset = df

            st.success("Dataset uploaded successfully!")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Rows", len(df))

            with col2:
                st.metric("Total Columns", len(df.columns))

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            st.subheader("Column Information")

            st.write(
                pd.DataFrame({
                    "Column": df.columns,
                    "Data Type": df.dtypes.astype(str).values
                })
            )

        except Exception as error:
            st.error(f"Unable to process file: {error}")

# AI Assistant
elif page == "AI Assistant":

    st.title("AI Data Assistant")

    st.info(
        "AI integration is coming soon. "
        "You'll be able to ask questions about your datasets."
    )

# Analysis History
elif page == "Analysis History":

    st.title("Analysis History")

    st.info(
        "Your previous analyses will appear here "
        "once database integration is implemented."
    )
