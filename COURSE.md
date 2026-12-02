# Instructor guide: Spec-Driven Agentic Code Development with Kiro

Two-day, 200-level course. Source agenda: `docs/Course_Agenda_Spec_Driven_Agentic_Code_Development_with_Kiro.pdf`.

Students build their own apps in the labs: a weather app (Day 1, greenfield) and a micro-blogging app (Day 2, brownfield). The instructor demos use a different app, the **URL shortener** (Python, FastAPI, SQLite), so students are not copying the instructor. The URL shortener is greenfield on Day 1 and becomes the brownfield app on Day 2.

## Git notes
You're on demo-built now. To go back to a clean baseline, run git checkout main, which removes the built code from your working folder.

To restore the built app later, run git checkout demo-built, or git checkout demo-built -- app tests requirements.txt .gitignore to bring just the code into main.

## Demo schedule

Demo minutes come from the Demo column of the agenda.

### Day 1: Foundations and Core Methodology

| Time | Module | Demo slot | Demo file |
|---|---|---|---|
| 9:00 - 9:30 | M0 Course Introduction | none | |
| 9:30 - 10:30 | M1 Intro to Agentic Development with Kiro | 5 min | [01-m1-first-interaction](demos/01-m1-first-interaction.md) |
| 10:45 - 12:40 | M2 Spec-Driven Development with Feature Specs | 15 min | [02-m2-feature-spec](demos/02-m2-feature-spec.md) |
| 1:40 - 3:20 | M3 Steering, Context, and Agent Control | 10 min | [03-m3-steering-context-supervised](demos/03-m3-steering-context-supervised.md) |
| 3:35 - 4:30 | M4 Bugfix Specs | none | |

### Day 2: Extending, Automating, and Scaling

| Time | Module | Demo slot | Demo file |
|---|---|---|---|
| 9:15 - 10:50 | M5 MCP Servers and Tool Integration | none scheduled; **Kiro CLI demo, about 10 min, taken from the 50 min lecture** | [04-m5-mcp-and-kiro-cli](demos/04-m5-mcp-and-kiro-cli.md) |
| 11:05 - 12:25 | M6 Kiro Powers | 5 min | [05-m6-powers](demos/05-m6-powers.md) |
| 1:25 - 2:55 | M7 Agent Hooks, Skills, and Custom Subagents | 5 min | [06-m7-hooks-and-subagents](demos/06-m7-hooks-and-subagents.md) |
| 3:10 - 4:15 | M8 Team Collaboration and Enterprise Governance | none | |

M4 and M8 have no demo slot. M5's lecture is the longest on Day 2, so it is the natural place for the CLI demo. Move it if your lecture runs long.

## How the demos build on each other

1. **M1:** a throwaway first interaction in an empty folder.
2. **M2:** the URL shortener feature spec (requirements, design, tasks) and a task run.
3. **M3:** steering, context providers and supervised mode, used on the URL shortener code from M2.
4. **M5:** MCP server and Kiro CLI against the same project.
5. **M6:** a Power, used to enhance the existing app.
6. **M7:** an agent hook and a custom subagent on the existing app.

Demos 03 to 06 need the app built in demo 02. Do a dry run before class and push the built code to a `demo-built` branch, as a fallback if a live task run goes wrong.

## Before each delivery

```bash
./scripts/teardown.sh          # remove generated code, db, venv and demo-created steering, hooks, agents, MCP config. Keeps the spec.
./scripts/teardown.sh --all    # also remove the url-shortener spec, to write it live
./scripts/teardown.sh --all -y # no confirmation prompt
```

Checklist:
- Python 3.10+ and `python3 -m venv` work in WSL.
- `uv`/`uvx` installed (needed for the MCP demo).
- Kiro CLI installed and signed in (needed for the CLI demo).
- The spec is committed (`git status` is clean) so you can restore it after `--all`: `git checkout -- .kiro`.
- Internet access for MCP and Powers demos.
