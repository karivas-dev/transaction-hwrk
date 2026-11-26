---
name: transaction-search
description: "Use when locating normalized transactions by ID, status, or currency, or when changing and validating the transaction search capability."
---

# Transaction Search

Find transactions in the current dataset using explicit criteria. The runtime
implementation is [`src/skills/transaction_search.py`](../../../src/skills/transaction_search.py);
this document describes how to use and maintain that implementation.

## Runtime behavior

- Search only normalized, valid transactions already loaded in the CLI.
- Accept one or more of `id`, `status`, and `currency`; all supplied criteria
  must match (AND).
- Compare status and currency without case sensitivity. Match IDs exactly.
- Reject empty criteria, unknown keys, and non-text values.
- Never infer missing criteria or alter the matching records.

To use it interactively, run `python3 main.py`, choose option `9`, select
`transaction_explorer`, and run `transaction_search`. Example arguments:

```json
{"status": "SUCCESS", "currency": "USD"}
```

See [examples.md](./examples.md) for a sample result.

## When changing the implementation

1. Keep the public `Skill.execute(context, arguments)` contract.
2. Update focused tests in `tests/test_agents.py` for matching and invalid
   arguments.
3. Run `python3 -m unittest discover -s tests -v`.
4. Update this guide and the README if accepted criteria or output change.
