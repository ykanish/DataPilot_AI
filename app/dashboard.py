import streamlit as st
import pandas as pd
import plotly.express as px
from backend.api_service import upload_dataset, get_dataset_analysis, get_dataset_performers, get_dataset_profitability, get_dataset_insights,get_dataset_correlation_insights, get_dataset_column_quality, get_dataset_data_quality, validate_dataset_column, clean_missing_values, clean_duplicate_records, convert_dataset_column_type, get_cleaned_dataset, ask_ai
from analytics.data_analysis import get_dataset_overview, get_column_information, get_numeric_columns, get_categorical_columns, get_category_counts, get_grouped_metrics, get_correlation_matrix, detect_outliers, get_statistical_summary, get_business_performance_summary, get_top_bottom_performers, get_profitability_analysis, get_correlation_insights, generate_business_insights
from analytics.predictive_analytics import forecast_sales
from analytics.advanced_analytics import detect_anomalies
from analytics.data_cleaning import get_missing_value_report,handle_missing_values, get_duplicate_report, remove_duplicates, convert_column_type, get_cleaning_summary, get_data_quality_report, get_column_quality_report, validate_column
# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="📊",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "ai_messages" not in st.session_state:
    st.session_state.ai_messages = []

if "dataset" not in st.session_state:
    st.session_state.dataset = None

if "cleaned_dataset" not in st.session_state:
    st.session_state.cleaned_dataset = None

if "dataset_id" not in st.session_state:
    st.session_state.dataset_id = None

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
        "Data Quality",
        "Advanced Analytics",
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
        type=["csv", "xlsx", "xls"]
    )

    if uploaded_file is not None:

        if st.button("Upload Dataset"):

            try:
                with st.spinner("Uploading dataset to FastAPI..."):

                    # Send dataset to FastAPI
                    result = upload_dataset(uploaded_file)

                    # Store backend dataset ID
                    st.session_state.dataset_id = result["dataset_id"]

                    # Keep a local copy for existing analytics pages
                    uploaded_file.seek(0)

                    if uploaded_file.name.lower().endswith(".csv"):
                        df = pd.read_csv(uploaded_file)
                    else:
                        df = pd.read_excel(uploaded_file)

                    st.session_state.dataset = df
                    st.session_state.cleaned_dataset = df.copy()

                st.success("Dataset uploaded successfully!")

                st.subheader("Backend Response")

                st.write("Dataset ID:", result["dataset_id"])

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Rows", result["total_rows"])
                col2.metric("Total Columns", result["total_columns"])
                col3.metric(
                    "Missing Values",
                    int(df.isnull().sum().sum())
                )

                st.subheader("Dataset Preview")

                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                st.subheader("Column Information")

                column_info = pd.DataFrame({
                    "Column": df.columns,
                    "Data Type": df.dtypes.astype(str).values,
                    "Missing Values": df.isnull().sum().values
                })

                st.dataframe(
                    column_info,
                    use_container_width=True
                )

            except Exception as error:
                st.error(f"Unable to upload dataset: {error}")




# ---------------- DATASET ANALYSIS ----------------

elif page == "Dataset Analysis":

    st.title("📊 Dataset Analysis")

    df = st.session_state.dataset

    if df is None:
        st.warning("Please upload a dataset first.")

    else:
        # Dataset Overview
        # Dataset Overview from FastAPI
        try:
            analysis_result = get_dataset_analysis(
                st.session_state.dataset_id
            )

            overview = analysis_result["dataset_overview"]
            performance = analysis_result["business_performance"]

        except Exception as error:
            st.error(f"Unable to fetch analysis from backend: {error}")
            st.stop()

        st.subheader("Dataset Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", f"{overview['total_rows']:,}")
        col2.metric("Total Columns", overview["total_columns"])
        col3.metric("Missing Values", overview["missing_values"])

        col4, col5 = st.columns(2)

        col4.metric("Duplicate Rows", overview["duplicate_rows"])
        col5.metric("Memory Usage", f"{overview['memory_usage']} MB")

        # 1. Business Performance Summary
        st.subheader("Business Performance Summary")

        try:
            analysis_result = get_dataset_analysis(
                st.session_state.dataset_id
            )

            summary = analysis_result["business_performance"]

            cols = st.columns(3)

            metrics = list(summary.items())

            for i, (key, value) in enumerate(metrics):
                with cols[i % 3]:
                    st.metric(
                        key.replace("_", " ").title(),
                        f"{value:,.2f}"
                    )

        except Exception as error:
            st.error(
                f"Unable to fetch business performance from backend: {error}"
            )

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

        # 3. Profitability Analysis

        st.subheader("Profitability Analysis")

        if all(c in df.columns for c in ["Sales", "Profit"]):

            group_column = st.selectbox(
                "Analyze Profitability By",
                df.select_dtypes(include="object").columns.tolist(),
                key="profitability_group"
            )

            try:
                profitability = get_dataset_profitability(
                    st.session_state.dataset_id,
                    group_column=group_column
                )

                profitability_data = profitability["profitability"]

                profitability_df = pd.DataFrame(profitability_data)

                st.dataframe(
                    profitability_df,
                    width="stretch"
                )

            except Exception as error:
                st.error(
                    f"Unable to fetch profitability analysis from backend: {error}"
                )

        else:
            st.info("Profitability analysis requires Sales and Profit columns.")

        st.divider()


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


# ---------------- DATA CLEANING ----------------

elif page == "Data Cleaning":

    st.title("🧹 Data Cleaning")
    st.write("Identify and clean issues in your uploaded dataset.")

    original_df = st.session_state.dataset
    dataset_id = st.session_state.dataset_id

    if original_df is None:
        st.warning("Please upload a dataset first.")

    elif dataset_id is None:
        st.warning("Dataset ID not found. Please upload your dataset again.")

    else:
        try:
            # Fetch the latest cleaned dataset from FastAPI
            cleaned_response = get_cleaned_dataset(dataset_id)

            cleaned_df = pd.DataFrame(
                cleaned_response["data"],
                columns=cleaned_response["columns"]
            )

            st.session_state.cleaned_dataset = cleaned_df

            # 1. Missing Value Analysis
            st.subheader("1. Missing Value Analysis")

            missing_report = get_missing_value_report(cleaned_df)
            st.dataframe(missing_report, width="stretch")

            strategy = st.selectbox(
                "Select Missing Value Strategy",
                ["mean", "median", "mode", "drop", "constant"],
                key="missing_strategy"
            )

            if st.button("Handle Missing Values"):
                with st.spinner("Handling missing values..."):
                    result = clean_missing_values(
                        dataset_id,
                        strategy=strategy
                    )

                st.success(result["message"])
                st.rerun()

            st.divider()

            # 2. Duplicate Detection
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

            keep_strategy = st.selectbox(
                "Select Duplicate Handling Strategy",
                ["first", "last", "none"],
                key="duplicate_strategy"
            )

            if st.button("Remove Duplicate Rows"):
                with st.spinner("Removing duplicate records..."):
                    result = clean_duplicate_records(
                        dataset_id,
                        keep=keep_strategy
                    )

                st.success(result["message"])
                st.rerun()

            st.divider()

            # 3. Data Type Conversion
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
                with st.spinner("Converting column data type..."):
                    result = convert_dataset_column_type(
                        dataset_id,
                        selected_column,
                        selected_type
                    )

                st.success(result["message"])
                st.rerun()

            st.divider()

            # 4. Cleaning Summary
            st.subheader("4. Cleaning Summary")

            summary = get_cleaning_summary(
                original_df,
                cleaned_df
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Original Rows", summary["original_rows"])
            col2.metric("Cleaned Rows", summary["cleaned_rows"])
            col3.metric("Rows Removed", summary["rows_removed"])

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

            # 5. Cleaned Dataset Preview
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

        except Exception as error:
            st.error(f"Data cleaning operation failed: {error}")


elif page == "Data Quality":

    st.title("Data Quality Assessment")

    if st.session_state.dataset is None:
        st.warning("Please upload a dataset first.")

    elif st.session_state.dataset_id is None:
        st.warning("Dataset ID not found. Please upload your dataset again.")

    else:
        df = st.session_state.dataset

        try:
            # Overall Quality Report from FastAPI
            quality_response = get_dataset_data_quality(
                st.session_state.dataset_id
            )

            quality = quality_response["data_quality"]

            st.subheader("Overall Quality Score")

            col1, col2, col3 = st.columns(3)

            col1.metric("Quality Score", f"{quality['quality_score']}%")
            col2.metric("Missing Values", quality["missing_values"])
            col3.metric("Duplicate Rows", quality["duplicate_rows"])

            st.divider()

            # Column Quality Report from FastAPI
            st.subheader("Column Quality Report")

            column_response = get_dataset_column_quality(
                st.session_state.dataset_id
            )

            column_report = pd.DataFrame(
                column_response["column_quality"]
            )

            st.dataframe(column_report, width="stretch")

            st.divider()

            # Column Validation from FastAPI
            st.subheader("Column Validation")

            selected_column = st.selectbox(
                "Select a column",
                df.columns,
                key="quality_validation_column"
            )

            validation_response = validate_dataset_column(
                st.session_state.dataset_id,
                selected_column
            )

            validation = validation_response["validation"]

            st.json(validation)

        except Exception as error:
            st.error(f"Unable to fetch data quality from backend: {error}")


elif page == "Advanced Analytics":

        st.title("Advanced Business Analytics")
        df=(
            st.session_state.cleaned_dataset
            if st.session_state.get("cleaned_dataset") is not None
            else st.session_state.dataset
        )
        # 1. Business Performance Summary
        st.subheader("Business Performance Summary")

        summary = get_business_performance_summary(df)

        cols = st.columns(3)

        metrics = list(summary.items())

        for i, (key, value) in enumerate(metrics):
            with cols[i % 3]:
                st.metric(
                    key.replace("_", " ").title(),
                    f"{value:,.2f}"
                )

        st.divider()

        # 2. Top and Bottom Performers
        st.subheader("Top & Bottom Performers")

        col1, col2 = st.columns(2)

        with col1:
            group_column = st.selectbox(
                "Group By",
                ["Category", "Sub-Category"]
                if all(c in df.columns for c in ["Category", "Sub-Category"])
                else df.select_dtypes(include="object").columns.tolist()
            )

        with col2:
            metric_column = st.selectbox(
                "Performance Metric",
                ["Sales", "Profit", "Quantity"]
            )

        if metric_column in df.columns:
            try:
                performers = get_dataset_performers(
                    st.session_state.dataset_id,
                    group_column=group_column,
                    metric_column=metric_column
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.write("Top Performers")
                    st.dataframe(performers["top_performers"])

                with col2:
                    st.write("Bottom Performers")
                    st.dataframe(performers["bottom_performers"])

            except Exception as error:
                st.error(f"Unable to fetch performers from backend: {error}")

        st.divider()

        # 4. Correlation Insights
        st.subheader("Correlation Insights")

        try:
            result = get_dataset_correlation_insights(
                st.session_state.dataset_id
            )

            correlation_insights = result["correlation_insights"]

            if correlation_insights:
                st.dataframe(
                    pd.DataFrame(correlation_insights),
                    width="stretch"
                )
            else:
                st.info("Not enough numerical data for correlation analysis.")

        except Exception as error:
            st.error(
                f"Unable to fetch correlation insights from backend: {error}"
            )

        st.divider()

        # 5. Automated Business Insights
        st.subheader("Automated Business Insights")

        try:
            business_insights = generate_business_insights(df)

            if business_insights:

                for index, insight in enumerate(business_insights, start=1):
                    st.success(f"Insight {index}: {insight}")

            else:
                st.info(
                    "No business insights could be generated. "
                    "Check whether your dataset contains the required columns."
                )

        except Exception as error:
            st.error(f"Unable to generate business insights: {error}")

        # 6. Machine Learning Anomaly Detection

        st.divider()
        st.subheader("Machine Learning Anomaly Detection")

        st.write(
            "Identify unusual records using the Isolation Forest "
            "machine learning algorithm."
        )

        contamination = st.slider(
            "Expected anomaly proportion",
            min_value=0.01,
            max_value=0.20,
            value=0.05,
            step=0.01
        )

        if st.button("Run Anomaly Detection"):
            try:
                with st.spinner("Detecting unusual patterns..."):

                    anomaly_results = detect_anomalies(
                        df,
                        contamination=contamination
                    )

                    st.session_state.anomaly_results = anomaly_results
                    st.session_state.anomaly_dataset_id = (
                        st.session_state.dataset_id
                    )

                st.success("Anomaly detection completed!")

            except Exception as error:
                st.error(f"Anomaly detection failed: {error}")

        anomaly_results = st.session_state.get("anomaly_results")

        if (
            anomaly_results is not None
            and st.session_state.get("anomaly_dataset_id")
            == st.session_state.dataset_id
        ):

            anomaly_counts = anomaly_results["Anomaly"].value_counts()

            normal_count = int(anomaly_counts.get("Normal", 0))
            anomaly_count = int(anomaly_counts.get("Anomaly", 0))

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Records", len(anomaly_results))
            col2.metric("Normal Records", normal_count)
            col3.metric("Anomalies Detected", anomaly_count)

            st.markdown("#### Detected Anomalies")

            anomalies = anomaly_results[
                anomaly_results["Anomaly"] == "Anomaly"
            ].sort_values("Anomaly_Score")

            st.dataframe(
                anomalies.head(100),
                use_container_width=True
            )

            if all(
                column in anomaly_results.columns
                for column in ["Sales", "Profit"]
            ):

                st.markdown("#### Anomaly Visualization")

                fig = px.scatter(
                    anomaly_results,
                    x="Sales",
                    y="Profit",
                    color="Anomaly",
                    hover_data=["Anomaly_Score"],
                    title="Sales vs Profit — Anomaly Detection"
                )

                st.plotly_chart(fig, use_container_width=True)
            
        # 7. Predictive Analytics - Sales Forecasting

       
        # 7. Predictive Analytics - Sales Forecasting

        st.divider()
        st.subheader("Sales Forecasting")

        st.write(
            "Predict future business performance using historical data."
        )

        from analytics.predictive_analytics import (
            get_date_columns,
            get_numeric_columns
        )

        date_columns = get_date_columns(df)
        numeric_columns = get_numeric_columns(df)

        if not date_columns:

            st.warning(
                "Sales forecasting is unavailable because your dataset "
                "does not contain a recognizable date column. "
                "Please upload a dataset containing transaction dates."
            )

        elif not numeric_columns:

            st.warning(
                "No numerical columns are available for forecasting."
            )

        else:

            col1, col2 = st.columns(2)

            with col1:
                date_column = st.selectbox(
                    "Select Date Column",
                    date_columns,
                    key="forecast_date_column"
                )

            with col2:
                sales_column = st.selectbox(
                    "Select Metric to Forecast",
                    numeric_columns,
                    index=(
                        numeric_columns.index("Sales")
                        if "Sales" in numeric_columns else 0
                    ),
                    key="forecast_sales_column"
                )

            forecast_months = st.selectbox(
                "Forecast Period",
                [3, 6, 9, 12],
                index=0,
                format_func=lambda x: f"Next {x} months",
                key="forecast_period"
            )

            if st.button("Generate Sales Forecast"):

                try:
                    with st.spinner("Training forecasting model..."):

                        forecast_result = forecast_sales(
                            df,
                            date_column=date_column,
                            sales_column=sales_column,
                            forecast_months=forecast_months
                        )

                        st.session_state.forecast_result = forecast_result
                        st.session_state.forecast_dataset_id = (
                            st.session_state.dataset_id
                        )

                    st.success("Forecast generated successfully!")

                except Exception as error:
                    st.error(f"Unable to generate forecast: {error}")

            forecast_result = st.session_state.get("forecast_result")

            if (
                forecast_result is not None
                and st.session_state.get("forecast_dataset_id")
                == st.session_state.dataset_id
            ):

                historical = forecast_result["historical_data"]
                forecast = forecast_result["forecast"]
                metrics = forecast_result["metrics"]

                st.markdown("#### Model Performance")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "MAE",
                    f"{metrics['MAE']:,.2f}"
                    if metrics["MAE"] is not None else "N/A"
                )

                col2.metric(
                    "RMSE",
                    f"{metrics['RMSE']:,.2f}"
                    if metrics["RMSE"] is not None else "N/A"
                )

                col3.metric(
                    "R² Score",
                    f"{metrics['R2']:.3f}"
                    if metrics["R2"] is not None else "N/A"
                )

                st.markdown("#### Forecast Results")

                st.dataframe(forecast, use_container_width=True)

                historical_chart = historical.rename(
                    columns={"Sales": "Amount"}
                ).copy()

                historical_chart["Type"] = "Historical"

                forecast_chart = forecast.rename(
                    columns={"Predicted_Sales": "Amount"}
                ).copy()

                forecast_chart["Type"] = "Predicted"

                chart_data = pd.concat(
                    [
                        historical_chart[["Date", "Amount", "Type"]],
                        forecast_chart[["Date", "Amount", "Type"]]
                    ],
                    ignore_index=True
                )

                fig = px.line(
                    chart_data,
                    x="Date",
                    y="Amount",
                    color="Type",
                    markers=True,
                    title=f"{sales_column} Forecast",
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )




# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.title("🤖 DataPilot AI Assistant")
    st.markdown(
        "Ask questions about your dataset and get insights "
        "powered by Amazon Nova Lite."
    )

    dataset_id = st.session_state.dataset_id

    if not dataset_id:
        st.info("Please upload a dataset first to start using AI Assistant.")

    else:
        df = st.session_state.cleaned_dataset

        if df is None:
            df = st.session_state.dataset

        # Dataset information
        st.markdown("### 📊 Connected Dataset")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Rows", f"{len(df):,}")

        with col2:
            st.metric("Total Columns", len(df.columns))

        with col3:
            st.metric("Dataset ID", dataset_id[:8] + "...")

        st.divider()

        # Chat controls
        col1, col2 = st.columns([5, 1])

        with col1:
            st.markdown("### 💬 Chat with your data")

        with col2:
            if st.button("Clear Chat"):
                st.session_state.ai_messages = []
                st.rerun()

        # Display chat history
        for message in st.session_state.ai_messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message["role"] == "assistant" and message.get("model"):
                    st.caption(f"Source: {message['model']}")

        # Chat input
        question = st.chat_input(
            "Ask something about your dataset..."
        )

        if question:

            # Display user question
            st.session_state.ai_messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            # Generate AI response
            with st.chat_message("assistant"):

                with st.spinner("DataPilot AI is thinking..."):

                    try:
                        result = ask_ai(
                            question=question,
                            dataset_id=dataset_id
                        )

                        answer = result.get(
                            "answer",
                            "I couldn't generate an answer."
                        )

                        model = result.get("model", "AI Assistant")

                        st.markdown(answer)
                        st.caption(f"Source: {model}")

                        st.session_state.ai_messages.append({
                            "role": "assistant",
                            "content": answer,
                            "model": model
                        })

                    except requests.exceptions.RequestException as error:

                        st.error(
                            f"Unable to connect to AI service: {error}"
                        )

                    except Exception as error:

                        st.error(f"Something went wrong: {error}")

# ---------------- ANALYSIS HISTORY ----------------

elif page == "Analysis History":

    st.title("📈 Analysis History")

    st.info(
        "Previous analyses will appear here after we implement "
        "database integration."
    )
