
#!/usr/bin/env bash

# SIM600 - Google Cloud Sensitive Data Protection API tests
# Reconstructed from the original Google Cloud Shell history.
# These are single-record tests, not the 1,000-record inspection job.
#
# Authentication uses the active Google Cloud identity.
# No access tokens are stored in this file.

# Documentation only: running this script sends new
# requests to Google Cloud Sensitive Data Protection.
# These requests may require billing and incur charges.

PROJECT_ID="sim600-patient-detection"
LOCATION="europe"

API_URL="https://dlp.googleapis.com/v2/projects/${PROJECT_ID}/locations/${LOCATION}/content:inspect"

# Test 1: Custom detector against a structured table row.
curl -sS -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "$API_URL" \
  -d '{
    "inspectConfig": {
      "customInfoTypes": [{
        "infoType": {"name": "CUSTOM_PATIENT_ID"},
        "regex": {
          "pattern": "patient_id:\\s*([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})",
          "groupIndexes": [1]
        },
        "likelihood": "POSSIBLE"
      }],
      "minLikelihood": "POSSIBLE",
      "includeQuote": true
    },
    "item": {
      "table": {
        "headers": [
          {"name": "record_id"},
          {"name": "record_text"}
        ],
        "rows": [{
          "values": [
            {"stringValue": "M0003"},
            {"stringValue": "patient_id: ef167059-cef0-12c4-49db-993ca3a20c01"}
          ]
        }]
      }
    }
  }'

# Test 2: Combined built-in and custom detectors.
curl -sS -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "$API_URL" \
  -d '{
    "inspectConfig": {
      "infoTypes": [
        {"name": "GENERIC_ID"},
        {"name": "MEDICAL_RECORD_NUMBER"}
      ],
      "customInfoTypes": [{
        "infoType": {"name": "CUSTOM_PATIENT_ID"},
        "regex": {
          "pattern": "patient_id:\\s*([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})",
          "groupIndexes": [1]
        },
        "likelihood": "POSSIBLE"
      }],
      "minLikelihood": "POSSIBLE",
      "includeQuote": true
    },
    "item": {
      "table": {
        "headers": [
          {"name": "record_id"},
          {"name": "record_text"}
        ],
        "rows": [{
          "values": [
            {"stringValue": "M0003"},
            {"stringValue": "patient_id: ef167059-cef0-12c4-49db-993ca3a20c01"}
          ]
        }]
      }
    }
  }'
