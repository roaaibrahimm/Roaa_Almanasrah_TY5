# DIAGNOSIS: NWS document assistant

- Name:
- Hardware tier used (A, B or C) and mode (`--no-llm` only, or with the chat model):
- Start time / end time:

## 1. Summary

`run_checks.py --no-llm` before your fixes: `passed __/21`. After your fixes: `passed __/21`.

| # | Symptom (short) | Root cause (file:line) | Fix (one line) | Commit | Verified by |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

Add rows as needed. Order them in the order you found them.

## 2. Findings

Copy this block for every fault you found.

### Finding 1: <short title>

- **Symptom**: what you observed, with the exact command and the relevant output lines.
- **Root cause**: `file.py:line`. Explain WHY this code produces the symptom (one short paragraph).
- **Evidence**: numbers or output that prove the cause (for example a score, a chunk count, a printed prompt,
  a test you wrote). Explain how you ruled out other explanations.
- **Fix**: what you changed and why this is the smallest correct change. Paste the diff or the commit hash.
- **Verification**: command and output after the fix. Did anything else change (side effects)?

## 3. Responses to the tickets

For each ticket: classification (code fault / data or content issue / expected behaviour / cannot
reproduce), the finding it relates to, and a reply to the user in 2 to 4 plain sentences.

### T-101
- Classification:
- Related finding:
- Reply to the user:

### T-102
- Classification:
- Related finding:
- Reply to the user:

### T-103
- Classification:
- Related finding:
- Reply to the user:

### T-104
- Classification:
- Related finding:
- Reply to the user:

## 4. Not done, risks and next steps

What you suspect but could not confirm in time, what you would test next, and any change you would
recommend that is not a bug fix (for example a new check in `run_checks.py`).
