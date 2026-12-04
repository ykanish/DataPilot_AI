
import pandas as pd


def get_dataset_overview(df: pd.DataFrame) -> dict:
    """
    Generate a summary of the uploaded dataset.
    """

    overview = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage": round(
            df.memory_usage(deep=True).sum() / (1024 * 1024),
            2
        )
    }

    return overview


def get_column_information(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return information about every column.
    """

    column_info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    return column_info

# ---------------- NUMERICAL ANALYSIS ----------------

def get_numeric_columns(df: pd.DataFrame) -> list:
    """
    Return all numerical column names.
    """

    return df.select_dtypes(
        include="number"
    ).columns.tolist()


# ---------------- CATEGORICAL ANALYSIS ----------------

def get_categorical_columns(df: pd.DataFrame) -> list:
    """
    Return all categorical column names.
    """

    return df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()


# ---------------- CATEGORY COUNTS ----------------

def get_category_counts(
    df: pd.DataFrame,
    column: str,
    limit: int = 10
) -> pd.DataFrame:
    """
    Return the most frequent values in a categorical column.
    """

    category_counts = (
        df[column]
        .astype("string")
        .fillna("Missing")
        .value_counts()
        .head(limit)
        .rename_axis("Category")
        .reset_index(name="Count")
    )

    return category_counts


# ---------------- BUSINESS METRICS ----------------

def get_grouped_metrics(
    df: pd.DataFrame,
    group_column: str,
    metric_column: str,
    aggregation: str = "sum"
) -> pd.DataFrame:
    """
    Calculate business metrics grouped by a selected column.
    """

    if group_column not in df.columns:
        raise ValueError(f"Column not found: {group_column}")

    if metric_column not in df.columns:
        raise ValueError(f"Column not found: {metric_column}")

    if aggregation not in ["sum", "mean", "count"]:
        raise ValueError("Unsupported aggregation method.")

    result = (
        df.groupby(group_column, dropna=False)[metric_column]
        .agg(aggregation)
        .reset_index()
    )

    result.columns = [group_column, metric_column]

    return result.sort_values(
        by=metric_column,
        ascending=False
    )

# ---------------- CORRELATION ANALYSIS ----------------

def get_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate correlations between numerical columns.
    """

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        return pd.DataFrame()

    correlation_matrix = numeric_df.corr(method="pearson")

    return correlation_matrix

# ---------------- OUTLIER DETECTION ----------------

def detect_outliers(
    df: pd.DataFrame,
    column: str
) -> pd.DataFrame:
    """
    Detect outliers in a numerical column using the IQR method.
    """

    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"Column must be numerical: {column}")

    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    outliers = df[
        (df[column] < lower_bound) |
        (df[column] > upper_bound)
    ]

    return outliers


# ---------------- STATISTICAL SUMMARY ----------------

def get_statistical_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate statistical summaries for numerical columns.
    """

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.empty:
        return pd.DataFrame()

    summary = numeric_df.describe().T

    summary = summary.rename(columns={
        "count": "Count",
        "mean": "Mean",
        "std": "Standard Deviation",
        "min": "Minimum",
        "25%": "25th Percentile",
        "50%": "Median",
        "75%": "75th Percentile",
        "max": "Maximum"
    })

    return summary.round(2)

# ---------------- BUSINESS PERFORMANCE SUMMARY ----------------

def get_business_performance_summary(df: pd.DataFrame) -> dict:
    """
    Generate key business performance metrics.
    """

    summary = {}

    numeric_columns = df.select_dtypes(include="number").columns

    for column in ["Sales", "Profit", "Quantity", "Discount"]:
        if column in numeric_columns:
            summary[f"total_{column.lower()}"] = round(
                df[column].sum(), 2
            )

            summary[f"average_{column.lower()}"] = round(
                df[column].mean(), 2
            )

    if "Profit" in df.columns and "Sales" in df.columns:
        total_sales = df["Sales"].sum()
        total_profit = df["Profit"].sum()

        summary["profit_margin"] = round(
            (total_profit / total_sales) * 100, 2
            if total_sales != 0 else 0
        )

    return summary

# ---------------- TOP & BOTTOM PERFORMERS ----------------

def get_top_bottom_performers(
    df: pd.DataFrame,
    group_column: str,
    metric_column: str,
    top_n: int = 5
) -> dict:
    """
    Identify top and bottom performers based on a selected metric.
    """

    if group_column not in df.columns:
        raise ValueError(f"Column '{group_column}' not found.")

    if metric_column not in df.columns:
        raise ValueError(f"Column '{metric_column}' not found.")

    grouped_data = (
        df.groupby(group_column)[metric_column]
        .sum()
        .sort_values(ascending=False)
    )

    return {
        "top_performers": grouped_data.head(top_n),
        "bottom_performers": grouped_data.tail(top_n).sort_values(),
    }

# ---------------- PROFITABILITY ANALYSIS ----------------

def get_profitability_analysis(
    df: pd.DataFrame,
    group_column: str
) -> pd.DataFrame:
    """
    Compare sales, profit, and profit margin across groups.
    """

    required_columns = [group_column, "Sales", "Profit"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Column '{column}' not found.")

    result = (
        df.groupby(group_column)
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Average_Profit=("Profit", "mean")
        )
        .reset_index()
    )

    result["Profit_Margin"] = (
        result["Total_Profit"] / result["Total_Sales"].replace(0, pd.NA)
    ) * 100

    result["Profit_Margin"] = result["Profit_Margin"].round(2)

    return result.sort_values(
        by="Total_Profit",
        ascending=False
    )

# ---------------- CORRELATION INSIGHTS ----------------

def get_correlation_insights(df: pd.DataFrame) -> list:
    """
    Generate simple insights from numerical column correlations.
    """

    correlation = df.select_dtypes(include="number").corr()

    insights = []

    columns = correlation.columns

    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):

            value = correlation.iloc[i, j]

            if pd.isna(value):
                continue

            strength = (
                "Strong" if abs(value) >= 0.7
                else "Moderate" if abs(value) >= 0.4
                else "Weak"
            )

            direction = (
                "positive" if value > 0
                else "negative"
            )

            insights.append({
                "column_1": columns[i],
                "column_2": columns[j],
                "correlation": round(value, 2),
                "strength": strength,
                "direction": direction
            })

    return sorted(
        insights,
        key=lambda x: abs(x["correlation"]),
        reverse=True
    )

# ---------------- AUTOMATED BUSINESS INSIGHTS ----------------

def generate_business_insights(df: pd.DataFrame) -> list:
    """
    Generate automatic business insights from the dataset.
    """

    insights = []

    # Sales and Profit by Category
    if all(col in df.columns for col in ["Category", "Sales", "Profit"]):

        category_data = df.groupby("Category").agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum")
        )

        highest_sales = category_data["Total_Sales"].idxmax()
        lowest_profit = category_data["Total_Profit"].idxmin()

        insights.append(
            f"{highest_sales} generates the highest total sales."
        )

        insights.append(
            f"{lowest_profit} has the lowest total profit."
        )

    # Overall Profit Margin
    if all(col in df.columns for col in ["Sales", "Profit"]):

        total_sales = df["Sales"].sum()
        total_profit = df["Profit"].sum()

        if total_sales != 0:
            margin = (total_profit / total_sales) * 100

            insights.append(
                f"Overall profit margin is {margin:.2f}%."
            )

    # Average Discount by Category
    if all(col in df.columns for col in ["Category", "Discount"]):

        discount_data = df.groupby("Category")["Discount"].mean()

        highest_discount = discount_data.idxmax()

        insights.append(
            f"{highest_discount} has the highest average discount."
        )

    return insights