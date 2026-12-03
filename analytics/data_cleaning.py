
import pandas as pd


# ---------------- MISSING VALUE REPORT ----------------

def get_missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a report of missing values in each column.
    """

    missing_report = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    missing_report = missing_report.sort_values(
        by="Missing Values",
        ascending=False
    )

    return missing_report

# ---------------- MISSING VALUE HANDLING ----------------

def handle_missing_values(
    df: pd.DataFrame,
    strategy: str = "mean"
) -> pd.DataFrame:
    """
    Handle missing values using the selected strategy.
    The original DataFrame remains unchanged.
    """

    cleaned_df = df.copy()

    if strategy == "drop":
        cleaned_df = cleaned_df.dropna()

    elif strategy == "mean":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            cleaned_df[column] = cleaned_df[column].fillna(
                cleaned_df[column].mean()
            )

    elif strategy == "median":
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            cleaned_df[column] = cleaned_df[column].fillna(
                cleaned_df[column].median()
            )

    elif strategy == "mode":
        for column in cleaned_df.columns:
            mode_values = cleaned_df[column].mode()

            if not mode_values.empty:
                cleaned_df[column] = cleaned_df[column].fillna(
                    mode_values.iloc[0]
                )

    elif strategy == "constant":
        cleaned_df = cleaned_df.fillna(0)

    else:
        raise ValueError("Unsupported missing value strategy.")

    return cleaned_df


# ---------------- DUPLICATE DETECTION ----------------

def get_duplicate_report(df: pd.DataFrame) -> dict:
    """
    Generate a report of duplicate records.
    """

    total_duplicates = int(df.duplicated().sum())

    duplicate_percentage = (
        round((total_duplicates / len(df)) * 100, 2)
        if len(df) > 0 else 0
    )

    return {
        "total_rows": len(df),
        "duplicate_rows": total_duplicates,
        "duplicate_percentage": duplicate_percentage
    }


# ---------------- DUPLICATE REMOVAL ----------------

def remove_duplicates(
    df: pd.DataFrame,
    keep: str = "first"
) -> pd.DataFrame:
    """
    Remove duplicate records without modifying the original DataFrame.
    """

    if keep not in ["first", "last", False]:
        raise ValueError("Invalid keep strategy.")

    cleaned_df = df.drop_duplicates(
        keep=keep
    ).copy()

    return cleaned_df


# ---------------- DATA TYPE CONVERSION ----------------

def convert_column_type(
    df: pd.DataFrame,
    column: str,
    data_type: str
) -> pd.DataFrame:
    """
    Convert a column to the selected data type.
    The original DataFrame remains unchanged.
    """

    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    cleaned_df = df.copy()

    try:
        if data_type == "integer":
            cleaned_df[column] = pd.to_numeric(
                cleaned_df[column],
                errors="raise"
            ).astype("Int64")

        elif data_type == "float":
            cleaned_df[column] = pd.to_numeric(
                cleaned_df[column],
                errors="raise"
            ).astype(float)

        elif data_type == "string":
            cleaned_df[column] = cleaned_df[column].astype("string")

        elif data_type == "datetime":
            cleaned_df[column] = pd.to_datetime(
                cleaned_df[column],
                errors="raise"
            )

        elif data_type == "boolean":
            cleaned_df[column] = cleaned_df[column].astype("boolean")

        else:
            raise ValueError("Unsupported data type.")

    except (ValueError, TypeError) as error:
        raise ValueError(
            f"Could not convert '{column}' to {data_type}: {error}"
        ) from error

    return cleaned_df


# ---------------- CLEANING SUMMARY ----------------

def get_cleaning_summary(
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame
) -> dict:
    """
    Compare the original and cleaned datasets.
    """

    original_missing = int(
        original_df.isnull().sum().sum()
    )

    cleaned_missing = int(
        cleaned_df.isnull().sum().sum()
    )

    original_duplicates = int(
        original_df.duplicated().sum()
    )

    cleaned_duplicates = int(
        cleaned_df.duplicated().sum()
    )

    return {
        "original_rows": len(original_df),
        "cleaned_rows": len(cleaned_df),
        "rows_removed": len(original_df) - len(cleaned_df),
        "original_missing_values": original_missing,
        "cleaned_missing_values": cleaned_missing,
        "missing_values_removed": original_missing - cleaned_missing,
        "original_duplicates": original_duplicates,
        "cleaned_duplicates": cleaned_duplicates
    }

