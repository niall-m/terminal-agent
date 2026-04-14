# Terminal Agent

This project is a small, educational coding agent built in Python on top of the Google Gemini API.

It is intentionally simple. The agent:
- accepts a user prompt from the command line
- sends that prompt to Gemini with a small set of tools
- lets the model inspect files, read files, write files, and run Python programs
- loops until the model either finishes the task or hits a maximum iteration limit

The included `calculator/` directory gives the agent a safe-ish toy codebase to inspect and modify.

## What This Project Is

This is a toy version of an "agentic coding" workflow similar in spirit to tools like Cursor Agent mode, Zed Agentic Mode, or Claude Code.

It is useful for:
- learning how function calling works
- understanding agent loops and message history
- experimenting with tool-using LLM behavior in a small local project

It is not a production-ready agent framework.

## How It Works

The agent has access to four tools:
- `get_files_info`: list files and directories
- `get_file_content`: read a file
- `write_file`: overwrite or create a file
- `run_python_file`: execute a Python file with optional arguments

At a high level, the flow is:
1. Read the user's prompt.
2. Send the prompt and conversation history to Gemini.
3. Execute any requested tool calls.
4. Append tool results back into the conversation.
5. Repeat until Gemini returns a final answer or the loop limit is reached.

The agent is restricted to the configured working directory in [config.py](/Users/niallmahford/Documents/Code/boots/build-ai-agent/terminal-agent/config.py:1), which currently points at `./calculator`.

## Setup

Requirements:
- Python 3.13+
- `uv`
- a Gemini API key

Install dependencies:

```bash
uv sync
```

Create a `.env` file with your API key:

```env
GEMINI_API_KEY=your_api_key_here
```

## Usage

Run the agent with a prompt:

```bash
uv run main.py "how does the calculator render results to the console?"
```

Run with verbose output:

```bash
uv run main.py --verbose "fix the bug in the calculator"
```

## Testing

Run the test suite with:

```bash
uv run python -m unittest test_main.py test_get_file_content.py test_get_files_info.py test_run_python_file.py test_write_file.py
```

## Safety Warning

Do not use this project as a real coding agent.

This repository is a teaching exercise, not a secure automation tool. Even mature coding agents can make unsafe edits, run the wrong commands, misunderstand instructions, or expose sensitive data through the tools they are given. This toy agent is much less hardened than commercial tools.

In particular:
- it can read and write files inside its configured working directory
- it can execute Python code
- it has minimal safeguards
- it is not designed for untrusted repositories, secrets, or important systems

Recommended use:
- run it only on disposable local projects
- keep the working directory narrow
- do not point it at personal files, production code, or sensitive data
- review every change it makes

Not recommended:
- production use
- autonomous use on important repositories
- giving it broad filesystem access
- encouraging others to rely on it as a safe or complete agent

## Summary

This project is a compact demo of tool-calling and agent loops. It is good for learning, experimenting, and understanding the mechanics behind coding agents.

It is not safe enough or robust enough to use as-is, and it should be treated as a toy.
