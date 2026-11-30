# Demo: Spec-driven development with Kiro (URL shortener)

Audience takeaway: write down what and how first, then let Kiro build against that spec, with tests that trace back to requirements.

Run time: about 30-40 minutes. Everything runs locally in WSL.

## Before you start

- Reset the demo: `./teardown.sh` (keeps the spec) or `./teardown.sh --all` (also removes the spec, to write it live).
- Check Python: `python3 --version` (3.10 or newer) and `python3 -m venv --help`.
- Open this folder in Kiro (WSL window).
- Tip: commit the finished spec once (`git add .kiro && git commit -m "Baseline spec"`). After a `--all` reset, `git checkout -- .kiro` brings it back.

## Part 1: Why a spec (3 min)

- Vibe coding is fast, but the intent lives only in the chat. A spec makes intent reviewable and repeatable.
- Three documents: requirements (what), design (how), tasks (steps).
- Each step is a checkpoint where a human reviews before code is written.

## Part 2: Requirements (8 min)

Prompt to give Kiro (new Spec session):

> Build a simple URL shortener in Python that runs locally in WSL. FastAPI with SQLite. REST API to create short links, a redirect endpoint with click counts, and a small stats page. Handle invalid URLs, code collisions, and unknown codes.

Show and discuss:
- The clarifying questions Kiro asks (framework, code format, URL rules). Your answers become decisions in the spec.
- EARS format: `WHEN ... THE system SHALL ...`. Each criterion is testable.
- Edge cases are already covered: non-http URLs (422), a 2048 character limit, collision retries (500 after 5), unknown code (404).
- Live edit: change a rule (for example, the URL limit from 2048 to 500) and show that design and tasks follow.

## Part 3: Design (6 min)

- Layers: routers, service layer, SQLite storage, code generator.
- Data model: one `links` table. The `short_code` primary key enforces uniqueness.
- Correctness properties, such as "redirect increments click count by exactly 1" and "unknown codes change nothing". Each links back to requirements.
- Decisions to point out: the raw URL is stored unchanged, and the code generator is injected so tests can force collisions.

## Part 4: Tasks and execution (10 min)

- Tasks are ordered bottom-up: database, codes and schemas, service, routers, wiring.
- Each task lists the requirements it satisfies.
- Optional tasks (marked `*`) are the tests. Decide live whether to include them.

Run it:
1. Click Run required tasks (or run a single task from `tasks.md`).
2. Watch Kiro create `app/`, `requirements.txt`, and tests.
3. At the checkpoints, show the test results.

## Part 5: Try the app (5 min)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app
```

uvicorn listens on 127.0.0.1, port 8000, by default. In a second terminal:

```bash
# create a link
curl -s -X POST localhost:8000/api/links \
  -H 'content-type: application/json' \
  -d '{"original_url": "https://kiro.dev"}'

# follow it (use the short_code from the response)
curl -i localhost:8000/<short_code>

# check details and click count
curl -s localhost:8000/api/links/<short_code>

# error cases
curl -i -X POST localhost:8000/api/links -H 'content-type: application/json' -d '{"original_url": "ftp://x.com"}'   # 422
curl -i localhost:8000/nope123                                                                                      # 404
```

Open `http://localhost:8000/stats` in a browser (Windows browsers can reach WSL on localhost) and show the click count rising. FastAPI also serves API docs at `/docs`.

Run the tests: `pytest`.

## Part 6: Change the spec, not just the code (5 min)

Pick one and do it as a second small spec or a spec edit:
- Link expiry: "Links expire after 7 days and return 410."
- Custom aliases: "A client may supply its own short code."
- Delete endpoint: `DELETE /api/links/{code}`.

Point out: update requirements first, then design, then tasks. The spec stays the source of truth.

## Wrap-up questions for the class

- Which part of the spec did you disagree with, and how would you change it?
- What would have been missing if you had gone straight to code?
- When is a spec overkill?

## Reset for next time

```bash
./teardown.sh          # remove code, db, venv; keep the spec
./teardown.sh --all    # also remove the spec
./teardown.sh --all -y # no confirmation prompt
```
