---
name: Bug report
about: Report a problem with the trading bot
title: "[BUG] "
labels: bug
assignees: ''
---

**Describe the bug**
A clear, concise description of what went wrong.

**Command run**
```
python -m bot.cli --symbol ... --side ... --type ... --quantity ... --price ...
```

**Expected behavior**
What you expected to happen.

**Actual behavior**
What actually happened. Please paste the relevant excerpt from `logs/trading_bot.log`
(remove/redact your API key if present — it shouldn't be logged, but double-check).

**Environment**
- OS:
- Python version:
- Installed via: (pip / Docker)
- `requirements.txt` versions unchanged? (yes/no)

**Additional context**
Anything else that might help — e.g. was this against Testnet or a modified base URL?
