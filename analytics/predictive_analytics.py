
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def get_date_columns(df: pd.DataFrame) -> list:
    """Identify genuine date columns, excluding numeric identifiers."""

    date_columns = []

    for column in df.columns:

        # Never interpret numeric columns as dates
        if pd.api.types.is_numeric_dtype(df[column]):
            continue

        if pd.api.types.is_datetime64_any_dtype(df[column]):
            date_columns.append(column)
            continue

        converted = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        if converted.notna().mean() >= 0.8:
            date_columns.append(column)

    return date_columns


def get_numeric_columns(df: pd.DataFrame) -> list:
    """Return numerical columns suitable for forecasting."""

    return df.select_dtypes(include="number").columns.tolist()


def prepare_sales_data(
    df: pd.DataFrame,
    date_column: str,
    sales_column: str
) -> pd.DataFrame:

    if date_column not in df.columns:
        raise ValueError(f"Date column '{date_column}' not found.")

    if sales_column not in df.columns:
        raise ValueError(f"Metric column '{sales_column}' not found.")

    data = df[[date_column, sales_column]].copy()

    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )

    data[sales_column] = pd.to_numeric(
        data[sales_column],
        errors="coerce"
    )

    data = data.dropna()

    if data.empty:
        raise ValueError("No valid date and numerical records found.")

    monthly_data = (
        data.set_index(date_column)[sales_column]
        .resample("MS")
        .sum()
        .reset_index()
    )

    monthly_data.columns = ["Date", "Sales"]

    if len(monthly_data) < 12:
        raise ValueError(
            "At least 12 months of historical data are required."
        )

    return monthly_data


def create_sales_features(data: pd.DataFrame) -> pd.DataFrame:

    features = data.copy()

    features["Month"] = features["Date"].dt.month
    features["Year"] = features["Date"].dt.year
    features["Quarter"] = features["Date"].dt.quarter

    features["Lag_1"] = features["Sales"].shift(1)
    features["Lag_2"] = features["Sales"].shift(2)
    features["Lag_3"] = features["Sales"].shift(3)

    features["Rolling_Mean_3"] = (
        features["Sales"].shift(1).rolling(3).mean()
    )

    return features.dropna().reset_index(drop=True)


def forecast_sales(
    df: pd.DataFrame,
    date_column: str,
    sales_column: str,
    forecast_months: int = 3
) -> dict:

    if not 1 <= forecast_months <= 12:
        raise ValueError("Forecast months must be between 1 and 12.")

    monthly_sales = prepare_sales_data(
        df,
        date_column,
        sales_column
    )

    feature_data = create_sales_features(monthly_sales)

    feature_columns = [
        "Month",
        "Year",
        "Quarter",
        "Lag_1",
        "Lag_2",
        "Lag_3",
        "Rolling_Mean_3"
    ]

    X = feature_data[feature_columns]
    y = feature_data["Sales"]

    # Chronological holdout evaluation
    if len(feature_data) >= 15:

        split_index = int(len(feature_data) * 0.8)

        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]

        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]

        evaluation_model = RandomForestRegressor(
            n_estimators=200,
            random_state=42
        )

        evaluation_model.fit(X_train, y_train)

        test_predictions = evaluation_model.predict(X_test)

        metrics = {
            "MAE": float(mean_absolute_error(y_test, test_predictions)),
            "RMSE": float(np.sqrt(mean_squared_error(y_test, test_predictions))),
            "R2": float(r2_score(y_test, test_predictions))
        }

    else:
        metrics = {
            "MAE": None,
            "RMSE": None,
            "R2": None
        }

    # Train final model on all historical data
    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42
    )

    model.fit(X, y)

    history = monthly_sales.copy()
    predictions = []

    for _ in range(forecast_months):

        next_date = history["Date"].max() + pd.DateOffset(months=1)

        feature_row = pd.DataFrame([{
            "Month": next_date.month,
            "Year": next_date.year,
            "Quarter": next_date.quarter,
            "Lag_1": history["Sales"].iloc[-1],
            "Lag_2": history["Sales"].iloc[-2],
            "Lag_3": history["Sales"].iloc[-3],
            "Rolling_Mean_3": history["Sales"].tail(3).mean()
        }])

        predicted_sales = float(
            model.predict(feature_row[feature_columns])[0]
        )

        predictions.append({
            "Date": next_date,
            "Predicted_Sales": predicted_sales
        })

        history = pd.concat([
            history,
            pd.DataFrame([{
                "Date": next_date,
                "Sales": predicted_sales
            }])
        ], ignore_index=True)

    return {
        "historical_data": monthly_sales,
        "forecast": pd.DataFrame(predictions),
        "metrics": metrics
    }
