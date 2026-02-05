# Import the built-in JSON library so we can load the NVD JSON file
import json

# Import datetime to generate ingestion timestamps
from datetime import datetime

# Import Path to handle file paths in a clean, cross-platform way
from pathlib import Path


from google.cloud import bigquery


def load_into_bigquery(records):
    """
    Insert parsed CVE records into BigQuery.
    """

    # Create BigQuery client (uses ADC automatically)
    client = bigquery.Client()

    # Fully-qualified table ID
    table_id = "threat-intel-platform-486417.threat_intel.raw_cves"

    # Insert rows
    errors = client.insert_rows_json(table_id, records)

    # Handle result
    if errors:
        print(" Errors occurred while inserting rows:")
        for error in errors[:5]:  # show first few only
            print(error)
    else:
        print(f" Successfully inserted {len(records)} records into BigQuery")





def extract_english_description(descriptions):
    """
    Given a list of description objects, return the English description text.

    Example input:
    [
        {"lang": "en", "value": "Some description"},
        {"lang": "es", "value": "Descripcion"}
    ]
    """

    # Loop through each description object in the list
    for d in descriptions:
        # Check if the language is English
        if d.get("lang") == "en":
            # Return the English description text
            return d.get("value")

    # If no English description was found, return None
    return None


def  extract_cvss_score_and_severity(metrics):
    """
    Extract CVSS severity and base score.
    We prefer CVSS v4.0 if available.
    """

    # Check if CVSS v4.0 metrics exist
    if "cvssMetricV40" in metrics:
        # Take the first CVSS v4.0 entry (NVD usually provides one)
        cvss_entry = metrics["cvssMetricV40"][0]

        # Extract the actual CVSS data object
        cvss_data = cvss_entry["cvssData"]

        # Return severity and numeric base score
        return (
            cvss_data.get("baseSeverity"),
            cvss_data.get("baseScore")
        )

    # If CVSS v4.0 is missing, return None values for now
    return None, None



def parse_single_cve(vuln):
    """
    Normalize a single NVD CVE record into our BigQuery schema.
    """

    cve = vuln.get("cve", {})

    # Extract CVE ID
    cve_id = cve.get("id")

    # Extract timestamps
    published_date = cve.get("published")
    last_modified_date = cve.get("lastModified")

    # Extract English description
    description = extract_english_description(
        cve.get("descriptions", [])
    )

    # Extract CVSS score + severity
    severity,score = extract_cvss_score_and_severity(
        cve.get("metrics", {})
    )

    return {
        "cve_id": cve_id,
        "published_date": published_date,
        "last_modified_date": last_modified_date,
        "severity": severity,
        "cvss_score": score,
        "description": description,
        "source_feed": "NVD",
        "ingested_at": datetime.utcnow().isoformat()
    }


# This block only runs when the file is executed directly
# (not when imported as a module)
if __name__ == "__main__":

    # 1. Path to the downloaded NVD JSON file
    json_path = Path(
        r"C:\Users\larma\OneDrive\Desktop\googleCloudprojects\data-platform\threat-intel-platform\data\nvdcve_2_2026.json"
    )

    # 2. Load the JSON file
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 3. Parse all CVEs
    parsed_records = []

    for vuln in data.get("vulnerabilities", []):
        try:
            record = parse_single_cve(vuln)   # ✅ FIXED
            parsed_records.append(record)
        except Exception as e:
            print(f"Skipping CVE due to error: {e}")

    # 4. Verification output
    print(f"\nTotal CVEs parsed: {len(parsed_records)}\n")

    for i, rec in enumerate(parsed_records[:3], start=1):
        print(f"Record {i}:")
        for k, v in rec.items():
            print(f" {k}: {v}")
        print("-" * 40)

    # 5. Load into BigQuery
    load_into_bigquery(parsed_records)
