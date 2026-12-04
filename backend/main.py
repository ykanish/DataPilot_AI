
from fastapi import FastAPI, UploadFile, File, HTTPException

from analytics.data_analysis import (
    get_dataset_overview,
    get_business_performance_summary,
    get_top_bottom_performers,
    get_profitability_analysis,
    get_correlation_insights,
    generate_business_insights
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

DATASETS = {}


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
