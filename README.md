# Coding Agent

A small terminal coding agent, built to teach how an agent "harness" works: a loop, tools, guardrails and context control.

## Project structure

| File | What it teaches |
|------|-----------------|
| `main.py` | The agent loop: ask the model, run its tool calls, send results back |
| `tools.py` | Tools (`read_file`, `write_file`, `list_files`, `bash`) and their schemas |
| `guardrails.py` | Token and step limits, and approval before `bash` or `write_file` |
| `context.py` | Truncating results, prompt caching, cost display, auto-compaction |
| `phases.py` | Running a plan phase by phase, each with a fresh context (ask the agent to execute your plan) |
| `pyproject.toml` | Python version and dependencies |

## Setup

You need Python 3.12+, [uv](https://docs.astral.sh/uv/) and an OpenAI API key.

```sh
git clone https://github.com/mubeen-bit/Coding-Agent.git
cd Coding-Agent
uv sync
echo "OPENAI_API_KEY=your-key-here" > .env
```

## Run

```sh
uv run main.py
```

Type a request, for example `list the files and explain main.py`. Type `exit` to quit.

The agent asks `y/n` before it runs a command or writes a file. Read it before you approve: `bash` is not sandboxed.
