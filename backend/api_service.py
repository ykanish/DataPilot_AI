import requests
from backend.config import API_BASE_URL


def upload_dataset(file):
    url = f"{API_BASE_URL}/upload-dataset"

    files = {
        "file": (
            file.name,
            file.getvalue(),
            file.type
        )
    }

    response = requests.post(url, files=files, timeout=120)

    response.raise_for_status()

    return response.json()


def get_dataset_analysis(dataset_id):
    url = f"{API_BASE_URL}/datasets/{dataset_id}/analysis"

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    return response.json()


def get_dataset_performers(dataset_id, group_column="Category",
                           metric_column="Profit", top_n=5):

    url = f"{API_BASE_URL}/datasets/{dataset_id}/performers"

    params = {
        "group_column": group_column,
        "metric_column": metric_column,
        "top_n": top_n
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    return response.json()


def get_dataset_profitability(dataset_id, group_column="Category"):

    url = f"{API_BASE_URL}/datasets/{dataset_id}/profitability"

    response = requests.get(
        url,
        params={"group_column": group_column},
        timeout=60
    )

    response.raise_for_status()

    return response.json()


def get_dataset_insights(dataset_id):

    url = f"{API_BASE_URL}/datasets/{dataset_id}/insights"

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    return response.json()

def get_dataset_correlation_insights(dataset_id):
    response = requests.get(
        f"{API_BASE_URL}/datasets/{dataset_id}/correlation-insights"
    )

    response.raise_for_status()

    return response.json()

def get_dataset_data_quality(dataset_id):
    url = f"{API_BASE_URL}/datasets/{dataset_id}/data-quality"
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    return response.json()

def get_dataset_column_quality(dataset_id):
    url = f"{API_BASE_URL}/datasets/{dataset_id}/column-quality"
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    return response.json()

def validate_dataset_column(dataset_id, column):
    url = f"{API_BASE_URL}/datasets/{dataset_id}/validate-column"
    response = requests.get(
        url,
        params={"column": column},
        timeout=60
    )
    response.raise_for_status()
    return response.json()

def clean_missing_values(dataset_id, strategy="mean"):
    response = requests.post(
        f"{API_BASE_URL}/datasets/{dataset_id}/clean/missing-values",
        params={"strategy": strategy}
    )
    response.raise_for_status()
    return response.json()


def clean_duplicate_records(dataset_id, keep="first"):
    response = requests.post(
        f"{API_BASE_URL}/datasets/{dataset_id}/clean/duplicates",
        params={"keep": keep}
    )
    response.raise_for_status()
    return response.json()


def convert_dataset_column_type(dataset_id, column, data_type):
    response = requests.post(
        f"{API_BASE_URL}/datasets/{dataset_id}/clean/convert-type",
        params={
            "column": column,
            "data_type": data_type
        }
    )
    response.raise_for_status()
    return response.json()

def get_cleaned_dataset(dataset_id):
    response = requests.get(
        f"{API_BASE_URL}/datasets/{dataset_id}/cleaned"
    )
    response.raise_for_status()
    return response.json()

def ask_ai(question, dataset_id=None):
    url = f"{API_BASE_URL}/ai/ask"

    payload = {
        "question": question,
        "dataset_id": dataset_id
    }

    response = requests.post(
        url,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()