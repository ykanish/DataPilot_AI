
from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.routes.ai_routes import router as ai_router

from analytics.data_analysis import (
    get_dataset_overview,
    get_business_performance_summary,
    get_top_bottom_performers,
    get_profitability_analysis,
    get_correlation_insights,
    generate_business_insights
)
from analytics.data_cleaning import (
    get_data_quality_report,
    get_column_quality_report,
    validate_column,
    get_missing_value_report,
    handle_missing_values,
    get_cleaning_summary,
    get_duplicate_report,
    remove_duplicates,
    convert_column_type
)

import pandas as pd
import numpy as np
import io
import uuid


app = FastAPI(
    title="DataPilot AI API",
    description="Backend API for DataPilot AI - Data Analytics Platform",
    version="1.0.0"
)

app.include_router(ai_router)


# ---------------- JSON CONVERSION ----------------

def convert_numpy_types(obj):

    if isinstance(obj, dict):
        return {
            str(key): convert_numpy_types(value)
            for key, value in obj.items()
        }

    if isinstance(obj, (list, tuple)):
        return [convert_numpy_types(value) for value in obj]

    if isinstance(obj, np.integer):
        return int(obj)

    if isinstance(obj, np.floating):
        return float(obj)

    if isinstance(obj, np.bool_):
        return bool(obj)

    if isinstance(obj, np.ndarray):
        return convert_numpy_types(obj.tolist())

    if isinstance(obj, pd.DataFrame):
        return convert_numpy_types(
            obj.astype(object).where(pd.notna(obj), None).to_dict(orient="records")
        )

    if isinstance(obj, pd.Series):
        return convert_numpy_types(obj.to_dict())

    if isinstance(obj, (pd.Timestamp,)):
        return obj.isoformat()

    if pd.isna(obj):
        return None

    return obj


# ---------------- DATASET STORAGE ----------------

# DATASETS = {}
# CLEANED_DATASETS = {}
from backend.dataset_store import DATASETS, CLEANED_DATASETS


@app.get("/")
def home():
    return {
        "message": "Welcome to DataPilot AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "DataPilot AI"
    }


# ---------------- DATASET UPLOAD API ----------------

@app.post("/upload-dataset")
async def upload_dataset(file: UploadFile = File(...)):

    try:
        contents = await file.read()
        filename = file.filename or ""

        if filename.lower().endswith(".csv"):
            df = pd.read_csv(io.BytesIO(contents))

        elif filename.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(contents))

        else:
            raise HTTPException(
                status_code=400,
                detail="Only CSV and Excel files are supported."
            )

        dataset_id = str(uuid.uuid4())
        DATASETS[dataset_id] = df

        response = {
            "dataset_id": dataset_id,
            "filename": filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": df.columns.tolist(),
            "preview": df.head(5).to_dict(orient="records")
        }

        return convert_numpy_types(response)

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to process file: {str(e)}"
        )

    finally:
        await file.close()


# ---------------- GET STORED DATASET ----------------

@app.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    df = DATASETS[dataset_id]

    response = {
        "dataset_id": dataset_id,
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": df.columns.tolist(),
        "preview": df.head(5).to_dict(orient="records")
    }

    return convert_numpy_types(response)


# ---------------- DATASET ANALYSIS API ----------------

@app.get("/datasets/{dataset_id}/analysis")
def analyze_dataset(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    df = DATASETS[dataset_id]

    response = {
        "dataset_id": dataset_id,
        "dataset_overview": get_dataset_overview(df),
        "business_performance": get_business_performance_summary(df)
    }

    return convert_numpy_types(response)


# ---------------- TOP & BOTTOM PERFORMERS API ----------------

@app.get("/datasets/{dataset_id}/performers")
def dataset_performers(
    dataset_id: str,
    group_column: str = "Category",
    metric_column: str = "Profit",
    top_n: int = 5
):

    if dataset_id not in DATASETS:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    if top_n < 1:
        raise HTTPException(
            status_code=400,
            detail="top_n must be at least 1."
        )

    df = DATASETS[dataset_id]

    try:
        result = get_top_bottom_performers(
            df, group_column, metric_column, top_n
        )

        response = {
            "top_performers": result["top_performers"].to_dict(),
            "bottom_performers": result["bottom_performers"].to_dict()
        }

        return convert_numpy_types(response)

    except (ValueError, KeyError) as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------------- PROFITABILITY ANALYSIS API ----------------

@app.get("/datasets/{dataset_id}/profitability")
def dataset_profitability(
    dataset_id: str,
    group_column: str = "Category"
):

    if dataset_id not in DATASETS:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    df = DATASETS[dataset_id]

    try:
        result = get_profitability_analysis(df, group_column)

        response = {
            "profitability": result.to_dict(orient="records")
        }

        return convert_numpy_types(response)

    except (ValueError, KeyError) as e:
        raise HTTPException(status_code=400, detail=str(e))

# Correlation Insights Endpoint
@app.get("/datasets/{dataset_id}/correlation-insights")
def dataset_correlation_insights(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found"
        )

    df = DATASETS[dataset_id]

    insights = get_correlation_insights(df)

    return convert_numpy_types({
        "correlation_insights": insights
    })


# ---------------- BUSINESS INSIGHTS API ----------------

@app.get("/datasets/{dataset_id}/insights")
def dataset_insights(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    df = DATASETS[dataset_id]

    response = {
        "insights": generate_business_insights(df)
    }

    return convert_numpy_types(response)

# ---------------- DATA QUALITY APIs ----------------

# Overall Data Quality Report
@app.get("/datasets/{dataset_id}/data-quality")
def dataset_data_quality(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = DATASETS[dataset_id]

    result = get_data_quality_report(df)

    return convert_numpy_types({
        "data_quality": result
    })

# ---------------- DATA CLEANING APIs ----------------

@app.post("/datasets/{dataset_id}/clean/missing-values")
def clean_missing_values(
    dataset_id: str,
    strategy: str = "mean"
):

    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = CLEANED_DATASETS.get(
        dataset_id,
        DATASETS[dataset_id]
    )

    try:
        missing_report = get_missing_value_report(df)

        cleaned_df = handle_missing_values(
            df,
            strategy=strategy
        )

        CLEANED_DATASETS[dataset_id] = cleaned_df

        cleaning_summary = get_cleaning_summary(
            df,
            cleaned_df
        )

        return convert_numpy_types({
            "message": "Missing values handled successfully.",
            "strategy": strategy,
            "missing_report": missing_report.to_dict(
                orient="records"
            ),
            "cleaning_summary": cleaning_summary
        })

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.post("/datasets/{dataset_id}/clean/duplicates")
def clean_duplicate_records(
    dataset_id: str,
    keep: str = "first"
):
    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = CLEANED_DATASETS.get(
        dataset_id,
        DATASETS[dataset_id]
    )

    try:
        duplicate_report = get_duplicate_report(df)

        if keep not in ["first", "last", "none"]:
            raise ValueError(
                "Invalid keep strategy. Use first, last, or none."
            )

        keep_value = False if keep == "none" else keep

        cleaned_df = remove_duplicates(
            df,
            keep=keep_value
        )

        CLEANED_DATASETS[dataset_id] = cleaned_df

        cleaning_summary = get_cleaning_summary(
            df,
            cleaned_df
        )

        return convert_numpy_types({
            "message": "Duplicate records handled successfully.",
            "keep_strategy": keep,
            "duplicate_report": duplicate_report,
            "cleaning_summary": cleaning_summary
        })

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.post("/datasets/{dataset_id}/clean/convert-type")
def clean_convert_column_type(
    dataset_id: str,
    column: str,
    data_type: str
):
    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = CLEANED_DATASETS.get(
        dataset_id,
        DATASETS[dataset_id]
    )

    try:
        cleaned_df = convert_column_type(
            df,
            column,
            data_type
        )

        CLEANED_DATASETS[dataset_id] = cleaned_df

        cleaning_summary = get_cleaning_summary(
            df,
            cleaned_df
        )

        return convert_numpy_types({
            "message": "Column data type converted successfully.",
            "column": column,
            "data_type": data_type,
            "cleaning_summary": cleaning_summary
        })

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

# Column Quality Report
@app.get("/datasets/{dataset_id}/column-quality")
def dataset_column_quality(dataset_id: str):

    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = DATASETS[dataset_id]

    result = get_column_quality_report(df)

    return convert_numpy_types({
        "column_quality": result.to_dict(orient="records")
    })


# Column Validation
@app.get("/datasets/{dataset_id}/validate-column")
def dataset_validate_column(
    dataset_id: str,
    column: str
):

    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = DATASETS[dataset_id]

    try:
        result = validate_column(df, column)

        return convert_numpy_types({
            "column": column,
            "validation": result
        })

    except (ValueError, KeyError) as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.get("/datasets/{dataset_id}/cleaned")
def get_cleaned_dataset(dataset_id: str):
    if dataset_id not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    df = CLEANED_DATASETS.get(
        dataset_id,
        DATASETS[dataset_id]
    )

    return convert_numpy_types({
        "columns": df.columns.tolist(),
        "data": df.to_dict(orient="records"),
        "total_rows": len(df),
        "total_columns": len(df.columns)
    })
