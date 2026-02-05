# Import FastAPI framework for building APIs
from fastapi import FastAPI, Query

# Import typing helpers for response models and optional parameters
from typing import List, Optional

# Import our BigQuery helper function that runs SQL queries
# from bigquery_client import query_bigquery

# Import the Pydantic schema that defines what a CVE record looks like

from api.schemas import CVERecord
from fastapi.middleware.cors import CORSMiddleware




# Create the FastAPI application instance
app = FastAPI(
    # Title shown in Swagger UI (/docs)
    title="Threat Intelligence API",

    # Description shown in Swagger UI
    description="API for querying CVE data stored in BigQuery",

    # API version
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------
# Health check endpoint
# -------------------------

# Define a GET endpoint at /health
@app.get("/health")
def health():
    # Return a simple JSON object indicating the service is alive
    return {"status": "ok"}


# -------------------------
# CVE query endpoint
# -------------------------

# Define a GET endpoint at /cves
# The response_model enforces the shape of returned data
@app.get("/cves", response_model=List[CVERecord])
def get_cves(
    severity: Optional[str] = Query(None),
    limit: int = Query(25, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """
    Fetch CVEs from BigQuery with optional severity filtering.
    """

    # Base SQL query selecting fields from the BigQuery table
    base_query = """
        SELECT
            cve_id,
            published_date,
            last_modified_date,
            severity,
            cvss_score,
            description,
            source_feed,
            ingested_at
        FROM `threat-intel-platform-486417.threat_intel.raw_cves`
    """







    # Dictionary to store query parameters safely
    params = {}

    
# Pagination
    params["limit"] = limit
    params["offset"] = offset

    # If a severity filter was provided by the client
    if severity:
        # Add a WHERE clause to the SQL query
        base_query += " WHERE severity = @severity"

        # Store severity parameter (normalized to uppercase)
        params["severity"] = severity.upper()

    # Add sorting and limit to the SQL query
        base_query += """
ORDER BY published_date DESC
LIMIT @limit OFFSET @offset
"""


    # Store limit parameter
    params["limit"] = limit

    # Execute the query using our BigQuery helper
    
    from api.bigquery_client import query_bigquery
    results = query_bigquery(base_query, params)

    # Return the query results (FastAPI auto-converts to JSON)
    return results
