# Demo 02 (M2, 15 min): Feature spec, URL shortener

Takeaway: write down what and how first, then let Kiro build against that spec, with tests that trace back to requirements.

## Setup
- `./scripts/teardown.sh` keeps the spec and clears the code. Use this for the 15 minute slot: generating a spec live takes longer than the slot.
- `./scripts/teardown.sh --all` removes the spec too. Only use it if you have a longer slot or want to show generation live (use the prompt below).
- Have a `demo-built` branch ready as a fallback (see COURSE.md).

## Script

### 1. The prompt (1 min)
New Spec session:
> Build a simple URL shortener in Python that runs locally in WSL. FastAPI with SQLite. REST API to create short links, a redirect endpoint with click counts, and a small stats page. Handle invalid URLs, code collisions, and unknown codes.

If the spec exists, show this prompt and say it produced the documents below.

### 2. Requirements (4 min)
- Clarifying questions Kiro asks (framework, code format, URL rules). Your answers become decisions in the spec.
- EARS format: `WHEN ... THE system SHALL ...`. Every criterion is testable.
- Edge cases already covered: non-http URLs (422), a 2048 character limit, collision retries (500 after 5), unknown code (404).
- Live edit: change the URL limit from 2048 to 500 and show the design and tasks follow.

### 3. Design (3 min)
- Layers: routers, service layer, SQLite storage, code generator.
- One `links` table. The `short_code` primary key enforces uniqueness.
- Correctness properties, such as "redirect increments click count by exactly 1". Each links back to requirements.
- Point out: the raw URL is stored unchanged, and the code generator is injected so tests can force collisions.

### 4. Tasks and execution (5 min)
- Tasks are ordered bottom-up and each lists the requirements it satisfies.
- Optional tasks (marked `*`) are the tests.
- Run Run required tasks, or one task, and show the file changes. Start the run, then talk through the design while it works.

### 5. Try the app (2 min, if the run finished)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app
```
In a second terminal:
```bash
curl -s -X POST localhost:8000/api/links -H 'content-type: application/json' -d '{"original_url": "https://kiro.dev"}'
curl -i localhost:8000/<short_code>          # 307 and a click is counted
curl -s localhost:8000/api/links/<short_code>
curl -i -X POST localhost:8000/api/links -H 'content-type: application/json' -d '{"original_url": "ftp://x.com"}'   # 422
curl -i localhost:8000/nope123               # 404
```
Open `http://localhost:8000/stats` in a Windows browser. Run `pytest` if the tests were included.

## Discussion prompts
- Which part of the spec would you change?
"A home page at / with a form to shorten a URL, shows the new short link, and links to the stats page. Add basic styling to the stats page."
- What would have been missing if you had gone straight to code?
- When is a spec overkill?
