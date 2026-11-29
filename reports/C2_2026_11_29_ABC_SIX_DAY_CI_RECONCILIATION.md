# C2 E2: original-source A/B/C six-day pilot CI reconciliation

Checked GitHub Actions run [46295173307](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46295173307) against provider records. Run status **completed**; conclusion **success**; latest head SHA `dd2ea6cf25ffef2063509443adf8a3b512ee10d4`.

## Job audit

```json
[
  {
    "name": "true-era5-six-frozen-days",
    "status": "completed",
    "conclusion": "success",
    "failed_steps": []
  }
]
```

## Artifact audit

```json
[
  {
    "name": "c2-e2-real-ERA5-six-day-2024-event-2023-control-ABC-UNAPPROVED",
    "artifact_id": 15324455833,
    "expired": false,
    "size": 2574,
    "digest": "sha256:7ae7d87bb3d6d8f4a2e784ca1d20d97d39e905723adc2516785944a912a9d02b"
  }
]
```

Scientific gate: **NO** A/B/C temperature-gap values or changed ±4C match classifications may be claimed solely from workflow metadata. A successful workflow needs original numeric artifact download, SHA integrity, daily UTC/source verification, and independent per-pair recomputation before research interpretation. Masks A/B/C remain unapproved geography and no causal or approved weather-exposure claim follows.
