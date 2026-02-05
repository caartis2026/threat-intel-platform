# Import BaseModel from Pydantic for data validation and serialization
from pydantic import BaseModel

# Import Optional type for fields that may be null
from typing import Optional

from datetime import datetime 
# Define a Pydantic model representing a CVE record

class CVERecord(BaseModel):
    # Unique CVE identifier (e.g., CVE-2026-0544)
    cve_id: str

    # When the CVE was published (BigQuery TIMESTAMP → datetime)
    published_date: Optional[datetime] = None

    # When the CVE was last modified
    last_modified_date: Optional[datetime] = None

    # Severity level (LOW, MEDIUM, HIGH, CRITICAL)
    severity: Optional[str] = None

    # CVSS base score
    cvss_score: Optional[float] = None

    # Vulnerability description
    description: Optional[str] = None

    # Source feed (may be null depending on ingestion)
    source_feed: Optional[str] = None

    # Ingestion timestamp
    ingested_at: Optional[datetime] = None

    class Config:
        from_attributes = True