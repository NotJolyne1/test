# My AI

A coding AI that runs on your own PC. It is free, needs no account or API key, and
follows the rules you write in `rules.md`.

It uses an existing open model (Qwen3) through [Ollama](https://ollama.com). `agent.py`
gives that model your rules and lets it read files, edit files and run commands.

## Setup

1. Install [Ollama](https://ollama.com/download) and [Python 3.9+](https://www.python.org/downloads/).
   On Windows, tick "Add Python to PATH" in the installer.
2. Download the model (about 5 GB):

       ollama pull qwen3:8b

3. Download this `my-ai` folder, open a terminal in it, and run:

       python agent.py --folder path/to/your/project

   On Mac or Linux use `python3`.

Then type what you want, for example: `make a snake game in Python`.

## Your rules

Open `rules.md` in any text editor and write what you want. Changes apply to your next message.

Rules are instructions to the model, and small models sometimes forget them. These limits
are built into the code, so the model can't skip them:

- It shows you every file change and asks before saving. Answer `a` to allow all file
  changes until you quit.
- It asks before every command.
- Its file tools can't touch anything outside the project folder.

A command you approve can do anything you can do on your PC, including outside the project
folder. Read it before you say yes.

## Choosing a model

Pick one that fits your graphics card's memory (or your RAM, which works but is much slower):

| Memory | Model |
| --- | --- |
| 4 GB | `qwen3:4b` |
| 8 GB | `qwen3:8b` (default) |
| 24 GB or more | `qwen3-coder:30b` |

Run `ollama pull <model>`, then add `--model <model>`. If you run out of memory, also add
`--context 8192`.

## Tests

    python -m unittest
