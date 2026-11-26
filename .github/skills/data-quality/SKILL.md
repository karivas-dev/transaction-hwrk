---
name: data-quality
description: "Use when auditing invalid transaction records, summarizing normalization errors, finding source positions, or maintaining the data-quality capability."
---

# Transaction Data Quality

Summarize invalid records produced by normalization without changing or
discarding them. The runtime implementation is
[`src/skills/data_quality.py`](../../../src/skills/data_quality.py).

## Runtime behavior

- Report the invalid-record count and total input count.
- Group identical validation messages and retain their original record
  positions.
- Recommend checks only when the observed messages support them.
- Accept no arguments; reject attempts to pass filters or mutation commands.
- Do not claim that errors were corrected or that invalid records are valid.

To use it interactively, run `python3 main.py`, choose option `9`, select
`data_quality_analyst`, and run `data_quality` with `{}`. See
[examples.md](./examples.md) for the output shape.

## When changing the implementation

1. Preserve each invalid record's original position and error messages.
2. Keep the public `Skill.execute(context, arguments)` contract.
3. Add focused tests in `tests/test_agents.py` for issue grouping and
   recommendations.
4. Run `python3 -m unittest discover -s tests -v`.
5. Update this guide and the README if the output or recommendation rules change.
