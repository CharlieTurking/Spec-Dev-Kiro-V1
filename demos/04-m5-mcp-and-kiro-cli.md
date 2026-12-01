# Demo 04 (M5, about 10 min): MCP server, then the same setup in Kiro CLI

Takeaway: MCP tools extend what Kiro can do, and the same configuration, steering and project rules work in the terminal through Kiro CLI.

M5 has no scheduled demo slot. Take the time from the 50 minute lecture.

## Setup
- `uv` and `uvx` installed (`uvx --version`).
- Kiro CLI installed and signed in. Install and sign-in steps are at https://kiro.dev/docs/cli/ . Check with `kiro-cli --version`.
- Workspace MCP config `.kiro/settings/mcp.json` does not exist. Teardown removes it.

## Part A: MCP server in the IDE (5 min)

1. Create `.kiro/settings/mcp.json`:
```json
{
  "mcpServers": {
    "aws-docs": {
      "command": "uvx",
      "args": ["awslabs.aws-documentation-mcp-server@latest"],
      "env": { "FASTMCP_LOG_LEVEL": "ERROR" },
      "disabled": false
    }
  }
}
```
2. Open the MCP Server view in the Kiro panel and show the server connecting. Config changes reconnect automatically.
3. Ask in chat:
   > Using the AWS documentation tools, what is the maximum payload size for a Lambda function invoked synchronously? Cite the page.
4. Point out the tool call in the chat, and the approval prompt before it runs.
5. Mention config levels: user `~/.kiro/settings/mcp.json`, workspace `.kiro/settings/mcp.json`. Workspace overrides user.

## Part B: Kiro CLI (5 min)

1. Show the project in a terminal (WSL):
```bash
cd ~/Spec-Dev-Kiro
kiro-cli
```
2. In the session, ask:
   > Summarise what this project does and list the API routes.
   Note that it reads the project, applies the steering file from demo 03 and uses the MCP server from Part A. Try the AWS docs question again to show the tool is available.
3. Useful commands to show:
   - `/context show` to see what is loaded.
   - `!pytest -q` to run a shell command directly.
   - `/chat save ./session.json` and `kiro-cli chat --resume` to continue later.
4. Headless one-shot, for scripts and CI:
```bash
kiro-cli chat --no-interactive "List the files in app/ and describe each in one line"
```
   Tools that need approval are not run unless you pass `--trust-tools` or `--trust-all-tools`. Mention this is a deliberate safety default.
5. Custom agents: `kiro-cli agent list` and `kiro-cli agent create <name>`. Tie this forward to M7.
6. Spec mode from the terminal: `kiro-cli chat --mode spec` (check this on your installed version first).

## Verify before class
CLI flags change between releases. Run `kiro-cli --help` and `kiro-cli chat --help` on the day, and check https://kiro.dev/docs/reference/cli-commands/ .

## Cleanup
`./scripts/teardown.sh` removes `.kiro/settings/mcp.json` and `session.json`.
