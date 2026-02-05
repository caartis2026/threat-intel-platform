# Import the BigQuery client library
from google.cloud import bigquery

# Import typing helpers
from typing import Dict, Any, List

# Internal singleton client (lazy)
_client = None


def get_client() -> bigquery.Client:
    """
    Lazily create and return a BigQuery client.
    This is REQUIRED for Windows + uvicorn --reload.
    """
    global _client
    if _client is None:
        _client = bigquery.Client()
    return _client


def query_bigquery(
    sql: str,
    params: Dict[str, Any] | None = None
) -> List[Dict[str, Any]]:
    """
    Execute a parameterized BigQuery SQL query
    and return results as dictionaries.
    """

    client = get_client()

    job_config = bigquery.QueryJobConfig()

    if params:
        job_config.query_parameters = [
            bigquery.ScalarQueryParameter(
                name,
                "STRING" if isinstance(value, str) else "INT64",
                value
            )
            for name, value in params.items()
        ]

    query_job = client.query(sql, job_config=job_config)
    results = query_job.result()

    return [dict(row) for row in results]
