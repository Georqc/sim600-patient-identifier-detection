# Detection Configuration

## Platform

- Google Cloud Storage
- Google Cloud Sensitive Data Protection
- Location: Europe multi-region
- Inspection type: One-time
- Sampling: No sampling (100% of files)
- Minimum likelihood: POSSIBLE

## Scenario A – Built-in Detection

InfoTypes:

- GENERIC_ID
- MEDICAL_RECORD_NUMBER

## Scenario B – Combined Detection

InfoTypes:

- GENERIC_ID
- MEDICAL_RECORD_NUMBER
- CUSTOM_PATIENT_ID

## Custom Detector

Name: CUSTOM_PATIENT_ID

Regular expression:

`patient_id:\s*([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})`

## Diagnostic Inspection

Two forms of diagnostic testing were performed:

### Single-record API tests

- Executed from Google Cloud Shell using curl.
- Used the Sensitive Data Protection content:inspect API.
- Tested CUSTOM_PATIENT_ID independently.
- Also tested CUSTOM_PATIENT_ID together with
  GENERIC_ID and MEDICAL_RECORD_NUMBER.
- Included both plain-text and structured-table input.

The relevant API requests are documented in
scripts/api_diagnostic_tests.sh.

### Custom-only inspection job

- Inspected the main dataset containing 1,000 identifiers.
- Used CUSTOM_PATIENT_ID without the built-in detectors.
- Reported 240 patient UUID findings.
- Achieved 100% precision and 60% recall.

The custom-only inspection job was separate from the
single-record API tests.

## Notes

Main Scenario B reported no CUSTOM_PATIENT_ID findings,
whereas the custom-only inspection job reported 240.

The cause of this difference was not established.
