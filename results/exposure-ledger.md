# Exposure ledger

What was seen before the seal, so later readers can judge what could have shaped the protocol.

| Date | What was run or read | Data seen | Part of evaluation cohort |
|---|---|---|---|
| 2026-12-02 | Paper Table 2 and Section 5.1 (reading stage) | Published break counts for 27 models | No |
| 2026-12-02 | Authors' C1 harness, t5-small row (baseline) | 3 breaks before, 0 after, output identical | No |
| 2026-12-02 | tests/test_extension.py under plain CPython | Inline and param forms give equal outputs on 3 seeds; no break counts | No (no GraphMend run) |

No extension program has been run under `jac run` before the seal.
