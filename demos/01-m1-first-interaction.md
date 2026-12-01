# Demo 01 (M1, 5 min): First interaction with Kiro

Goal: show the IDE, the two session types, and one quick agent action. No spec yet.

## Setup
- Run `./scripts/teardown.sh` first. Open the repo folder in Kiro (WSL window).

## Script

1. **Tour (1 min).** Point out the chat panel, the Specs and Steering sections of the Kiro panel, and the autopilot/supervised toggle.
2. **Two session types (1 min).** Vibe is conversational and exploratory. Spec is the structured requirements, design, tasks flow you will use next.
3. **First prompt (2 min).** In a Vibe session:
   > Create `scratch/hello.py` that prints a greeting, then explain what you did.
   Show the file diff, the explanation, and that you can revert the change.
4. **Bridge (1 min).** "That was one prompt and no record of intent. Next module we write the intent down first."

## Cleanup
`./scripts/teardown.sh` removes `scratch/`.
