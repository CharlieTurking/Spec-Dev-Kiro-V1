# Demo 03 (M3, 10 min): Steering, context providers, supervised mode

Takeaway: you control what Kiro knows (steering, context) and how much it does without asking (autopilot vs supervised).

## Setup
- The URL shortener code and tests from demo 02 exist (or check out `demo-built`).
- Steering templates are in `demos/steering-templates/`. Copy them in live (step 2 and 3). They are not in `.kiro/steering/` yet, so they do not apply until you add them.
- Teardown removes the copied files.

## Script

### 1. Without steering (1 min)
Vibe session:
> Add a `GET /health` endpoint that returns `{"status": "ok"}`.

Note the style Kiro picks (type hints, docstring or not). Revert the change.

### 2. Always-on steering (2 min)
Add `python-conventions.md` (Kiro panel, Steering, or copy it):
```bash
mkdir -p .kiro/steering
cp demos/steering-templates/python-conventions.md .kiro/steering/
```
Repeat the same `/health` prompt. Show the output now follows the rules. This file has no front matter, so it is included in every interaction.

### 3. Conditional steering (2 min)
Add `test-conventions.md`:
```bash
cp demos/steering-templates/test-conventions.md .kiro/steering/
```
Open the file and point at the front matter: `inclusion: fileMatch` and `fileMatchPattern: 'tests/**/*.py'`. It loads only when a matching file is in context.

Show the contrast:
1. Ask a non-test question: "What does `create_link` do?" The test rules are not applied.
2. Then:
   > Using #File tests/conftest.py, add a test for the `/health` endpoint.

   The test follows the naming, fixture and arrange/act/assert rules.

Other inclusion modes: `manual` (pull in with `#`) and `auto` (loaded when the request matches the file's description).

### 4. Context providers (2 min)
In chat, type `#` and attach context:
> Using #File app/service.py, explain how a click is recorded.
> Using #Folder app/routers, list every route and its status codes.

Point out `#Problems`, `#Terminal` and `#Git Diff` as other providers.

### 5. Supervised mode (3 min)
Switch to Supervised. Prompt:
> Add a `DELETE /api/links/{short_code}` endpoint.

Show the per-hunk accept/reject. Reject one hunk and accept the rest. Contrast with autopilot, where you review after the fact.

## Cleanup
`./scripts/teardown.sh` removes both copied steering files. Revert any code you do not want to keep with `git checkout -- .`.
