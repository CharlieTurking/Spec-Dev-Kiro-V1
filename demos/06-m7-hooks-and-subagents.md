# Demo 06 (M7, 5 min): Agent hook and custom subagent

Takeaway: hooks run automatically on events. Subagents are focused helpers with their own instructions and context.

## Setup
- The URL shortener code and tests exist, and `.venv` has pytest installed.
- `.kiro/hooks/` and any custom subagent from a previous delivery are removed. Teardown does this.

## Script

### 1. Agent hook: test on save (2 min)
Create a hook (Kiro panel, Agent Hooks, or ask Kiro to create one):
- Trigger: `PostFileSave`
- Matcher: `\.py$`
- Action: command `.venv/bin/pytest -q`

Edit and save a Python file (for example change a status message in `app/routers/links.py`). Show the hook run and the test result. Break something on purpose to show a failing run, then fix it.

The hook lives in `.kiro/hooks/<id>.json`, so it is committed and shared with the team. Mention other triggers: `PreToolUse`, `PostToolUse`, `PostTaskExec`, `Stop`.

### 2. Custom subagent (3 min)
Create a custom subagent named `test-reviewer`. Use the Kiro UI or ask Kiro to create it, with these instructions:
> Review the tests in `tests/` against the acceptance criteria in the url-shortener requirements. List any criterion with no test. Do not edit files.

Invoke it:
> Use the test-reviewer subagent to check which requirements have no test coverage.

Show that it runs in its own context and returns a summary. Point out that the main chat is not filled with its working notes.

## Verify before class
Subagent creation steps differ between Kiro versions. Do the flow once on the day and update step 2 if the UI has changed.

## Cleanup
`./scripts/teardown.sh` removes `.kiro/hooks/` and `.kiro/agents/`.
