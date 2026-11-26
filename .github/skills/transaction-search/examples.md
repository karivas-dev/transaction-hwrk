# Transaction search examples

With the bundled sample data, arguments
`{"status": "SUCCESS", "currency": "USD"}` match two transactions. The result
uses the common `SkillResult` shape:

```json
{
  "skill_name": "transaction_search",
  "summary": "Coincidencias encontradas: 2.",
  "data": {
    "criteria": {
      "status": "SUCCESS",
      "currency": "USD"
    },
    "count": 2,
    "transactions": [
      {
        "id": "tx_001",
        "amount": "100.50",
        "currency": "USD",
        "timestamp": "2025-03-10T14:22:00",
        "status": "SUCCESS",
        "source": "standard"
      },
      {
        "id": "204",
        "amount": "10050",
        "currency": "USD",
        "timestamp": "2025-03-10T14:22:00",
        "status": "SUCCESS",
        "source": "provider_total"
      }
    ]
  }
}
```

An empty object is rejected because at least one criterion is required.
`{"source": "standard"}` is rejected because `source` is not a supported search
criterion.
