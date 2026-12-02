---
name: test-reviewer
description: Reviews tests in tests/ against the url-shortener acceptance criteria and lists criteria with no test. Read-only.
tools: ["read"]
includeMcpJson: false
includePowers: false
resources:
  - file://.kiro/specs/url-shortener/requirements.md
permissions:
  rules:
    - capability: fs_write
      match: ["**"]
      effect: deny
---

Review the tests in `tests/` against the acceptance criteria in the url-shortener requirements. List any criterion with no test. Do not edit files.
