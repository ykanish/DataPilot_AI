
import streamlit as st
import pandas as pd
import plotly.express as px
from analytics.data_analysis import get_dataset_overview, get_column_information, get_numeric_columns, get_categorical_columns, get_category_counts, get_grouped_metrics, get_correlation_matrix, detect_outliers, get_statistical_summary
from analytics.data_cleaning import get_missing_value_report,handle_missing_values, get_duplicate_report, remove_duplicates, convert_column_type, get_cleaning_summary
# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="📊",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "dataset" not in st.session_state:
    st.session_state.dataset = None

if "navigation" not in st.session_state:
    st.session_state.navigation = "Dashboard"


def go_to_upload():
    st.session_state.navigation = "Upload Dataset"


# ---------------- SIDEBAR ----------------

st.sidebar.title("🚀 DataPilot AI")
st.sidebar.caption("AI-Powered Data Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Dataset",
        "Dataset Analysis",
        "Data Cleaning",
        "AI Assistant",
        "Analysis History"
    ],
    key="navigation"
)

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("Welcome to DataPilot AI 👋")
    st.write("Your intelligent business data analytics platform.")

    df = st.session_state.dataset

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Datasets Loaded",
            1 if df is not None else 0
        )

    with col2:
        st.metric(
            "Total Rows",
            f"{len(df):,}" if df is not None else 0
        )

    with col3:
        st.metric(
            "Total Columns",
            len(df.columns) if df is not None else 0
        )

    st.divider()

    if df is not None:
        st.subheader("Current Dataset")
        st.success("Your dataset is ready for analysis.")

        st.dataframe(df.head(5), use_container_width=True)

    else:
        st.subheader("Getting Started")
        st.info("Upload your first dataset to start exploring your business data.")

        st.button(
            "Upload Dataset",
            on_click=go_to_upload
        )


# ---------------- UPLOAD DATASET ----------------

elif page == "Upload Dataset":

    st.title("📂 Upload Your Dataset")

    st.write("Upload a CSV or Excel file to begin your analysis.")

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx"]
    )

    if uploaded_file:

        try:
            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.session_state.dataset = df

            st.success("Dataset uploaded successfully!")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Rows", f"{len(df):,}")
            col2.metric("Total Columns", len(df.columns))
            col3.metric(
                "Missing Values",
                int(df.isnull().sum().sum())
            )

            st.subheader("Dataset Preview")
            st.dataframe(df.head(10), use_container_width=True)

            st.subheader("Column Information")

            column_info = pd.DataFrame({
                "Column": df.columns,
                "Data Type": df.dtypes.astype(str).values,
                "Missing Values": df.isnull().sum().values
            })

            st.dataframe(column_info, use_container_width=True)

        except Exception as error:
            st.error(f"Unable to process file: {error}")



# ---------------- DATASET ANALYSIS ----------------

elif page == "Dataset Analysis":

    st.title("📊 Dataset Analysis")

    df = st.session_state.dataset

    if df is None:
        st.warning("Please upload a dataset first.")

    else:
        # Dataset Overview
        overview = get_dataset_overview(df)

        st.subheader("Dataset Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", f"{overview['total_rows']:,}")
        col2.metric("Total Columns", overview["total_columns"])
        col3.metric("Missing Values", overview["missing_values"])

        col4, col5 = st.columns(2)

        col4.metric("Duplicate Rows", overview["duplicate_rows"])
        col5.metric("Memory Usage", f"{overview['memory_usage']} MB")

        st.divider()

        # Column Information
        st.subheader("Column Information")

        column_info = get_column_information(df)

        st.dataframe(
            column_info,
            width="stretch"
        )

        st.divider()

        # Data Visualization
        st.subheader("📈 Interactive Data Visualization")

        numeric_columns = get_numeric_columns(df)
        categorical_columns = get_categorical_columns(df)

        # Numerical Analysis
        st.markdown("### 1. Numerical Analysis")

        if numeric_columns:

            selected_numeric = st.selectbox(
                "Select a numerical column",
                numeric_columns
            )

            fig = px.histogram(
                df,
                x=selected_numeric,
                title=f"Distribution of {selected_numeric}",
                template="plotly_white"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("No numerical columns found.")

        st.divider()

        # Categorical Analysis
        st.markdown("### 2. Categorical Analysis")

        if categorical_columns:

            selected_category = st.selectbox(
                "Select a categorical column",
                categorical_columns
            )

            category_counts = get_category_counts(
                df,
                selected_category
            )

            fig = px.bar(
                category_counts,
                x="Category",
                y="Count",
                title=f"Top 10 Values in {selected_category}",
                template="plotly_white"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("No categorical columns found.")
            
        st.divider()

        # ---------------- BUSINESS INTELLIGENCE ----------------

        st.subheader("💼 Business Intelligence")

        st.write(
            "Analyze business performance across different "
            "categories, regions and metrics."
        )

        if numeric_columns and categorical_columns:

            col1, col2, col3 = st.columns(3)

            with col1:
                group_column = st.selectbox(
                    "Group By",
                    categorical_columns,
                    key="business_group"
                )

            with col2:
                metric_column = st.selectbox(
                    "Business Metric",
                    numeric_columns,
                    key="business_metric"
                )

            with col3:
                aggregation = st.selectbox(
                    "Calculation",
                    ["sum", "mean", "count"],
                    key="business_aggregation"
                )

            business_data = get_grouped_metrics(
                df,
                group_column,
                metric_column,
                aggregation
            )

            fig = px.bar(
                business_data,
                x=group_column,
                y=metric_column,
                title=f"{aggregation.title()} of {metric_column} by {group_column}",
                template="plotly_white",
                text_auto=".2s"
            )

            st.plotly_chart(fig, width="stretch")

            st.subheader("Business Metrics Table")

            st.dataframe(
                business_data,
                width="stretch"
            )

        else:
            st.info(
                "Business analysis requires at least one numerical "
                "and one categorical column."
            )


        # ---------------- CORRELATION ANALYSIS ----------------

        st.divider()
        st.subheader("📊 Correlation Analysis")

        correlation_matrix = get_correlation_matrix(df)

        if not correlation_matrix.empty:

            fig = px.imshow(
                correlation_matrix,
                text_auto=".2f",
                color_continuous_scale="RdBu_r",
                zmin=-1,
                zmax=1,
                title="Correlation Heatmap",
                template="plotly_white"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info(
                "Correlation analysis requires at least "
                "two numerical columns."
            )


        # ---------------- OUTLIER DETECTION ----------------

        st.divider()
        st.subheader("🔍 Outlier Detection")

        if numeric_columns:

            selected_outlier_column = st.selectbox(
                "Select a numerical column to detect outliers",
                numeric_columns,
                key="outlier_column"
            )

            outliers = detect_outliers(
                df,
                selected_outlier_column
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Records",
                f"{len(df):,}"
            )

            col2.metric(
                "Outliers Detected",
                f"{len(outliers):,}"
            )

            outlier_percentage = (
                len(outliers) / len(df) * 100
                if len(df) > 0 else 0
            )

            col3.metric(
                "Outlier Percentage",
                f"{outlier_percentage:.2f}%"
            )

            if not outliers.empty:
                st.subheader("Detected Outlier Records")
                st.dataframe(
                    outliers,
                    width="stretch"
                )
            else:
                st.success("No outliers detected in this column.")

        else:
            st.info("No numerical columns available for outlier detection.")


        # ---------------- STATISTICAL SUMMARY ----------------

        st.divider()
        st.subheader("📈 Statistical Summary")

        statistical_summary = get_statistical_summary(df)

        if not statistical_summary.empty:

            st.write(
                "A statistical overview of all numerical columns "
                "in your dataset."
            )

            st.dataframe(
                statistical_summary,
                width="stretch"
            )

        else:
            st.info("No numerical columns available for statistical analysis.")


# ---------------- DATA CLEANING ----------------

elif page == "Data Cleaning":

    st.title("🧹 Data Cleaning")
    st.write("Identify and clean issues in your uploaded dataset.")

    original_df = st.session_state.dataset

    if original_df is None:
        st.warning("Please upload a dataset first.")

    else:
        if "cleaned_dataset" not in st.session_state:
            st.session_state.cleaned_dataset = original_df.copy()

        cleaned_df = st.session_state.cleaned_dataset

        st.subheader("1. Missing Value Analysis")

        missing_report = get_missing_value_report(cleaned_df)
        st.dataframe(missing_report, width="stretch")

        strategy = st.selectbox(
            "Select Missing Value Strategy",
            ["mean", "median", "mode", "drop", "constant"],
            key="missing_strategy"
        )

        if st.button("Handle Missing Values"):
            try:
                st.session_state.cleaned_dataset = handle_missing_values(
                    cleaned_df,
                    strategy
                )
                st.success("Missing values handled successfully!")
                st.rerun()
            except ValueError as error:
                st.error(str(error))

        st.divider()

        st.subheader("2. Duplicate Detection")

        duplicate_report = get_duplicate_report(cleaned_df)

        col1, col2 = st.columns(2)

        col1.metric(
            "Duplicate Rows",
            duplicate_report["duplicate_rows"]
        )

        col2.metric(
            "Duplicate Percentage",
            f"{duplicate_report['duplicate_percentage']}%"
        )

        if st.button("Remove Duplicate Rows"):
            st.session_state.cleaned_dataset = remove_duplicates(
                cleaned_df
            )
            st.success("Duplicate rows removed!")
            st.rerun()

        st.divider()

        st.subheader("3. Data Type Conversion")

        selected_column = st.selectbox(
            "Select Column",
            cleaned_df.columns.tolist(),
            key="conversion_column"
        )

        selected_type = st.selectbox(
            "Select New Data Type",
            ["integer", "float", "string", "datetime", "boolean"],
            key="conversion_type"
        )

        if st.button("Convert Data Type"):
            try:
                st.session_state.cleaned_dataset = convert_column_type(
                    cleaned_df,
                    selected_column,
                    selected_type
                )
                st.success("Data type converted successfully!")
                st.rerun()
            except (ValueError, TypeError) as error:
                st.error(str(error))

        st.divider()

        st.subheader("4. Cleaning Summary")

        summary = get_cleaning_summary(
            original_df,
            cleaned_df
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Original Rows",
            summary["original_rows"]
        )

        col2.metric(
            "Cleaned Rows",
            summary["cleaned_rows"]
        )

        col3.metric(
            "Rows Removed",
            summary["rows_removed"]
        )

        col4, col5 = st.columns(2)

        col4.metric(
            "Missing Values Removed",
            summary["missing_values_removed"]
        )

        col5.metric(
            "Remaining Duplicates",
            summary["cleaned_duplicates"]
        )

        st.divider()

        st.subheader("5. Cleaned Dataset Preview")

        st.dataframe(
            cleaned_df.head(10),
            width="stretch"
        )

        csv_data = cleaned_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Cleaned Dataset",
            data=csv_data,
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )

# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.title("🤖 AI Data Assistant")

    st.info(
        "AI integration will be added in a later milestone. "
        "You'll be able to ask questions about your uploaded datasets."
    )


# ---------------- ANALYSIS HISTORY ----------------

elif page == "Analysis History":

    st.title("📈 Analysis History")

    st.info(
        "Previous analyses will appear here after we implement "
        "database integration."
    )
