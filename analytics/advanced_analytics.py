
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer


def detect_anomalies(
    df: pd.DataFrame,
    contamination: float = 0.05
) -> pd.DataFrame:
    """
    Detect unusual records using Isolation Forest.

    Returns the original records with anomaly labels and scores.
    """

    if df.empty:
        raise ValueError("Dataset is empty.")

    if not 0 < contamination < 0.5:
        raise ValueError("Contamination must be between 0 and 0.5.")

    numeric_df = df.select_dtypes(include="number").copy()

    if numeric_df.empty:
        raise ValueError(
            "Anomaly detection requires at least one numerical column."
        )

    # Replace infinite values with missing values
    numeric_df = numeric_df.replace([np.inf, -np.inf], np.nan)

    # Remove columns containing only missing values
    numeric_df = numeric_df.dropna(axis=1, how="all")

    if numeric_df.empty:
        raise ValueError("No usable numerical data found.")

    # Identify rows that contain at least one numerical value
    valid_rows = numeric_df.notna().any(axis=1)

    if valid_rows.sum() < 10:
        raise ValueError(
            "At least 10 usable records are required."
        )

    # Fill missing numerical values with column medians
    imputer = SimpleImputer(strategy="median")
    prepared_data = imputer.fit_transform(
        numeric_df.loc[valid_rows]
    )

    # Train Isolation Forest
    model = IsolationForest(
        contamination=contamination,
        random_state=42
    )

    predictions = model.fit_predict(prepared_data)
    scores = model.decision_function(prepared_data)

    # Preserve the original dataset
    results = df.copy()

    results["Anomaly"] = pd.Series(
        index=results.index,
        dtype="object"
    )

    results["Anomaly_Score"] = np.nan

    results.loc[valid_rows, "Anomaly"] = np.where(
        predictions == -1,
        "Anomaly",
        "Normal"
    )

    results.loc[valid_rows, "Anomaly_Score"] = scores

    return results
