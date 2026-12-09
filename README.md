# SIM600 – Patient Identifier Detection in Cloud Storage

## Project Overview

This project was conducted as part of the SIM600 Cloud Security course at University West.

The objective was to investigate whether customized detection rules improve the identification of patient identifiers in cloud storage compared with built-in detection mechanisms alone.

The experiment used Google Cloud Storage and Google Cloud Sensitive Data Protection to inspect synthetic healthcare identifiers obtained from Synthea.

## Research Question

To what extent do customized detection rules improve the identification of patient identifiers in cloud storage compared with built-in detection mechanisms alone?

## Dataset

Two datasets were used:

| Dataset | Patient | Provider | Organization | Total |
| ------- | ------: | -------: | -----------: | ----: |
| Pilot   |      10 |       10 |           10 |    30 |
| Main    |     400 |      300 |          300 | 1,000 |

The identifiers originated from synthetic Synthea records.

The main dataset included three context categories:

- Explicit context: 600 identifiers
- Indirect context: 300 identifiers
- Neutral context: 100 identifiers

These context labels were assigned for the experiment and are not original Synthea fields.

## Experimental Configurations

### Scenario A – Built-in Detection

Enabled detectors:

- `GENERIC_ID`
- `MEDICAL_RECORD_NUMBER`

### Scenario B – Combined Detection

Enabled detectors:

- `GENERIC_ID`
- `MEDICAL_RECORD_NUMBER`
- `CUSTOM_PATIENT_ID`

The custom rule was designed to recognize UUIDs preceded by `patient_id:`.

Both scenarios used one-time inspections, no file sampling, the Europe multi-region, and a minimum likelihood threshold of `POSSIBLE`.

Detailed settings are documented in `config/detection_config.md`.

## Diagnostic Tests

Additional tests examined the behavior of the custom detector:

1. Single-record API tests executed using Google Cloud Shell and the Sensitive Data Protection `content:inspect` API.
2. A separate custom-only inspection job on the main dataset.

The API requests are documented in `scripts/api_diagnostic_tests.sh`.

These tests are separate from the original pilot and main inspection results.

## Results

### Findings by Detector

| Detector                | Pilot A | Pilot B |    Main A |    Main B |
| ----------------------- | ------: | ------: | --------: | --------: |
| `GENERIC_ID`            |      29 |      29 |     1,554 |     1,554 |
| `MEDICAL_RECORD_NUMBER` |       0 |       0 |        40 |        40 |
| `CUSTOM_PATIENT_ID`     |       0 |      10 |         0 |         0 |
| **Total**               |  **29** |  **39** | **1,594** | **1,594** |

In the main experiment, 1,000 `GENERIC_ID` findings corresponded to artificial CSV record identifiers. Of the remaining generic findings, 553 were complete healthcare UUIDs and one was a partial identifier.

### Detection Performance

| Metric          | Main A: Generic Screening | Main B: CUSTOM_PATIENT_ID findings only | Diagnostic: Custom Only |
| --------------- | ------------------------: | --------------------------------------: | ----------------------: |
| True positives  |                       225 |                                       0 |                     240 |
| False positives |                       328 |                                       0 |                       0 |
| False negatives |                       175 |                                     400 |                     160 |
| True negatives  |                       272 |                                     600 |                     600 |
| Precision       |                     40.7% |                               Undefined |                    100% |
| Recall          |                     56.3% |                                      0% |                     60% |
| F1-score        |                     47.2% |                                      0% |                     75% |

**Important:** Main A measures generic UUID screening against patient ground truth. The other columns measure detections labeled as patient identifiers. These are different evaluation objectives. Main B's custom-only column includes only `CUSTOM_PATIENT_ID` findings, even though its inspection job also used built-in detectors.

An F1-score of 0% is used as a scoring convention when the custom detector reports no positive findings.

The separate diagnostic inspection detected 240 patient UUIDs with explicit labels. It missed 120 patient UUIDs with indirect context and 40 with neutral context.

The combined Scenario B inspection reported no custom findings. The reason for the difference between Scenario B and the diagnostic inspection was not established.

## Repository Structure

```text
sim600-patient-identifier-detection/
├── README.md
├── config/
│   └── detection_config.md
├── data/
│   ├── SIM600_main_input_1000.csv
│   └── SIM600_pilot_input.csv
├── results/
│   ├── i-sim600-diagnostic-custom-only-1
│   ├── i-sim600-main-scenario-a-1
│   ├── i-sim600-main-scenario-b-1
│   ├── i-sim600-pilot-scenario-a-1
│   ├── i-sim600-pilot-scenario-b-1
│   └── SIM600_Experiment_Analysis_VERIFIED.xlsx
└── scripts/
    ├── SIM600_score_results.py
    └── api_diagnostic_tests.sh
```

## Reproducibility

The repository contains the synthetic input datasets, documented detector settings, exported inspection findings, analysis workbook, and supporting scripts.

The original inspections were performed in Google Cloud. The API diagnostic script documents selected single-record tests and does not recreate the full inspection jobs.

The published analysis provides record-level results and derived performance metrics. The original ground-truth files are not included in the repository.

Running new Google Cloud inspections requires an appropriately configured Google Cloud environment and may incur costs.

## Limitations

This experiment used synthetic identifiers and experimentally assigned context labels. Results may not generalize to real healthcare systems.

The customized detector only recognized the explicit `patient_id:` label, limiting recall for indirectly or neutrally labeled patient identifiers.

The cause of the discrepancy between the combined inspection and the separate custom-only inspection was not established.

## Data Source

Synthea – Synthetic Patient Population Simulator

https://synthetichealth.github.io/synthea/
