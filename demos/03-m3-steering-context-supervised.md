# Demo 03 (M3, 10 min): Steering, context providers, supervised mode

Takeaway: you control what Kiro knows (steering, context) and how much it does without asking (autopilot vs supervised).

## Setup
- The URL shortener code from demo 02 exists (or check out `demo-built`).
- `.kiro/steering/python-conventions.md` does not exist yet. Teardown removes it.

## Script

### 1. Without steering (2 min)
Vibe session:
> Add a `GET /health` endpoint that returns `{"status": "ok"}`.

Note the style Kiro picks (type hints, docstring or not). Revert the change.

### 2. Add steering (3 min)
Create `.kiro/steering/python-conventions.md` (Kiro panel, Steering, add) with:
```markdown
# Python conventions
- Use type hints on every function signature.
- Every public function has a one-line docstring.
- Tests go in `tests/` and are named `test_<module>.py`.
- Return JSON error bodies as `{"detail": "<message>"}`.
```
Repeat the same `/health` prompt. Show the output now follows the rules. Explain inclusion modes: always, `fileMatch`, `manual`, `auto`.

### 3. Context providers (2 min)
In chat, type `#` and attach context:
> Using #File app/service.py, explain how a click is recorded.
> Using #Folder app/routers, list every route and its status codes.

Point out `#Problems`, `#Terminal` and `#Git Diff` as other context providers.

### 4. Supervised mode (3 min)
Switch to Supervised. Prompt:
> Add a `DELETE /api/links/{short_code}` endpoint.

Show the per-hunk accept/reject. Reject one hunk and accept the rest. Contrast with autopilot, where you review after the fact.

## Cleanup
`./scripts/teardown.sh` removes the demo steering file. Revert any code you do not want to keep with `git checkout -- .`.
