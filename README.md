# Coding Agent

A small terminal coding agent, built to teach how an agent "harness" works: a loop, tools, guardrails and context control.

## Project structure

| File | What it teaches |
|------|-----------------|
| `main.py` | The agent loop: ask the model, run its tool calls, send results back |
| `tools.py` | Tools (`read_file`, `write_file`, `list_files`, `bash`) and their schemas |
| `guardrails.py` | Token and step limits, and approval before `bash` or `write_file` |
| `context.py` | Truncating results, token display, auto-compaction |
| `phases.py` | Running a plan phase by phase, each with a fresh context (ask the agent to execute your plan) |
| `pyproject.toml` | Python version and dependencies |

## Setup

You need Python 3.12+, [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com).

```sh
git clone https://github.com/mubeen-bit/Coding-Agent.git
cd Coding-Agent
uv sync
ollama pull qwen3.5:4b
printf 'FROM qwen3.5:4b\nPARAMETER num_ctx 16384\n' > Modelfile
ollama create qwen-agent -f Modelfile && rm Modelfile
printf 'OPENAI_BASE_URL=http://localhost:11434/v1\nOPENAI_API_KEY=ollama\nMODEL=qwen-agent\n' > .env
```

If Ollama isn't running or `MODEL` isn't installed, the agent uses OpenAI's `gpt-4.1-mini` instead (paid; needs a real `OPENAI_API_KEY`). The startup line shows which one is in use.

## Run

```sh
uv run main.py
```

Type a request, for example `list the files and explain main.py`. Type `exit` to quit.

The agent asks `y/n` before it runs a command or writes a file. Read it before you approve: `bash` is not sandboxed.
