
import json
import re
import pandas as pd

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from backend.dataset_store import DATASETS, CLEANED_DATASETS
from backend.services.bedrock_service import bedrock_service

router = APIRouter(
    prefix="/ai",
    tags=["AI Assistant"]
)


class AIQuestionRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    dataset_id: Optional[str] = None


class AIQuestionResponse(BaseModel):
    question: str
    answer: str
    model: str


def build_dataset_context(df):
    """Build compact context for questions sent to the LLM."""

    context = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": df.columns.tolist(),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "missing_values": {
            column: int(count)
            for column, count in df.isnull().sum().items()
        },
        "numeric_summary": df.describe(
            include="number"
        ).replace({float("nan"): None}).to_dict(),
        "sample_records": df.head(5).to_dict(
            orient="records"
        )
    }

    return json.dumps(context, default=str)


def find_column(question, columns):
    """Find a dataset column explicitly mentioned in the question."""

    question_lower = question.lower()

    for column in sorted(columns, key=len, reverse=True):
        pattern = r"(?<!\w)" + re.escape(str(column).lower()) + r"(?!\w)"

        if re.search(pattern, question_lower):
            return column

    return None


def calculate_with_python(question, df):
    """
    Handle supported numerical questions without calling Bedrock.
    Return None when the question is not supported.
    """

    q = question.lower()

    # Count records
    if re.search(r"\b(how many rows|number of rows|total rows|count rows|record count)\b", q):
        return f"The dataset contains {len(df):,} records."

    # Identify a column for numerical calculations
    column = find_column(question, df.columns)

    if column is None:
        return None

    # Numerical operations only
    if not pd.api.types.is_numeric_dtype(df[column]):
        return None

    values = df[column].dropna()

    if values.empty:
        return f"There are no available numerical values in '{column}'."

    # Sum / total
    if re.search(r"\b(total|sum|overall|combined)\b", q):
        result = values.sum()
        return f"The total {column} is {result:,.2f}."

    # Average / mean
    if re.search(r"\b(average|avg|mean)\b", q):
        result = values.mean()
        return f"The average {column} is {result:,.2f}."

    # Maximum
    if re.search(r"\b(highest|maximum|max|largest|highest value)\b", q):
        result = values.max()
        return f"The highest {column} is {result:,.2f}."

    # Minimum
    if re.search(r"\b(lowest|minimum|min|smallest|lowest value)\b", q):
        result = values.min()
        return f"The lowest {column} is {result:,.2f}."

    return None


@router.post("/ask", response_model=AIQuestionResponse)
def ask_ai(request: AIQuestionRequest):

    try:
        context = ""

        if request.dataset_id:

            if request.dataset_id not in DATASETS:
                raise HTTPException(
                    status_code=404,
                    detail="Dataset not found."
                )

            # Prefer cleaned data when available.
            df = CLEANED_DATASETS.get(
                request.dataset_id,
                DATASETS[request.dataset_id]
            )

            # First try to answer using Python.
            python_answer = calculate_with_python(
                request.question,
                df
            )

            if python_answer is not None:
                return AIQuestionResponse(
                    question=request.question,
                    answer=python_answer,
                    model="Python / Pandas"
                )

            # Only build LLM context if Bedrock is needed.
            context = build_dataset_context(df)

        # Use Bedrock for questions Python cannot handle.
        answer = bedrock_service.generate_response(
            question=request.question,
            context=context
        )

        return AIQuestionResponse(
            question=request.question,
            answer=answer,
            model="Amazon Nova Lite"
        )

    except HTTPException:
        raise

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unexpected AI service error."
        )
