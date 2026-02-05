# SCHEMA.md

## Raw Table Schema

### Table Name
raw_cves

### Dataset
threat_intel

### Description
This table stores raw CVE records ingested from the National Vulnerability Database (NVD) JSON 2.0 feeds.  
Minimal transformations are applied to preserve source fidelity while enabling downstream analytics.

---

## Table Schema Definition

| Column Name        | Type      | Mode      | Description |
|--------------------|-----------|-----------|-------------|
| cve_id             | STRING    | REQUIRED  | CVE identifier (e.g., CVE-2024-12345) |
| published_date     | TIMESTAMP | NULLABLE  | CVE publish timestamp |
| last_modified_date | TIMESTAMP | NULLABLE  | CVE last modified timestamp |
| severity           | STRING    | NULLABLE  | CVSS base severity (LOW, MEDIUM, HIGH, CRITICAL) |
| cvss_score         | FLOAT     | NULLABLE  | CVSS base score |
| description        | STRING    | NULLABLE  | English CVE description |
| source_feed        | STRING    | REQUIRED  | Source feed name (e.g., CVE-Recent, CVE-2026) |
| ingested_at        | TIMESTAMP | REQUIRED  | UTC timestamp when record was ingested |

---

## Ingestion Notes

- One row represents one CVE record
- CVSS v3.1 is preferred when available
- Missing values are allowed except for required fields
- `ingested_at` is populated at ingestion time

---

## Design Rationale

- Raw ingestion table (no deduplication)
- Append-only write pattern
- Serves as source for downstream transformed tables

---

## Change Log

- v1.0 — Initial schema definition for NVD CVE ingestion

---

## Verification

Implemented in:
- BigQuery Dataset: threat_intel
- Table: raw_cves
