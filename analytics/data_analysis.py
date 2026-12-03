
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
