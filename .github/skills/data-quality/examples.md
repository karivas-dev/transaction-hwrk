# Data quality examples

With `data/invalid_transactions.json`, the auditor reports six invalid records,
groups the observed validation messages, and includes the source positions.
Its `SkillResult.data` follows this shape:

```json
{
  "invalid_records": 6,
  "total_records": 6,
  "issues": [
    {
      "error": "La fecha tiene un formato desconocido.",
      "count": 1,
      "positions": [4]
    }
  ],
  "recommendations": [
    "Revise los formatos de fecha admitidos en rules.json."
  ]
}
```

The actual issue list and recommendations depend on the input records. An
empty set of invalid records produces zero issues and no recommendations.
