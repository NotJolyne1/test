#!/usr/bin/env python3
"""A small coding AI that runs on your own computer using Ollama.

Usage:  python agent.py --folder path/to/project
Your rules live in rules.md, next to this file.
"""
import argparse
import difflib
import json
import os
import platform
import re
import signal
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

RULES_FILE = Path(__file__).resolve().parent / "rules.md"
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_OUTPUT = 12_000     # characters of tool output shown to the model
MAX_STEPS = 30          # tool rounds allowed per message
COMMAND_TIMEOUT = 120   # seconds


def tool(name, description, **params):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {
            "type": "object", "required": list(params),
            "properties": {k: {"type": "string", "description": v}
                           for k, v in params.items()}}}}


TOOLS = [
    tool("list_files", "List all files under a folder of the project.",
         path="Folder relative to the project, '.' for all of it"),
    tool("read_file", "Read a text file.", path="File path relative to the project"),
    tool("search", "Find lines containing some text, in all project files.",
         text="Text to look for (not case sensitive)"),
    tool("write_file", "Create a file, or replace a whole file.",
         path="File path relative to the project", content="Full new file content"),
    tool("edit_file", "Replace one piece of text in an existing file.",
         path="File path relative to the project",
         old_text="Exact text to replace; must appear exactly once",
         new_text="Text to put in its place"),
    tool("run_command", "Run a shell command in the project folder and get its output.",
         command="The command to run"),
]
TOOL_ARGS = {t["function"]["name"]: t["function"]["parameters"]["required"] for t in TOOLS}


def shorten(text, limit=MAX_OUTPUT):
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n... [{len(text) - 2 * half} characters cut] ...\n{text[-half:]}"


def read_text(path):
    with open(path, encoding="utf-8", newline="") as f:   # newline="" keeps CRLF visible
        return f.read()


class Tools:
    """The things the AI can do. Changes and commands need the user's approval."""

    def __init__(self, folder, ask=input):
        self.root = Path(folder).resolve()
        self.ask = ask
        self.allow_edits = False

    def run(self, name, args):
        if name not in TOOL_ARGS:
            return f"Error: there is no tool called {name}"
        if not isinstance(args, dict):
            return "Error: tool arguments must be an object"
        missing = [a for a in TOOL_ARGS[name] if not isinstance(args.get(a), str)]
        if missing:
            return f"Error: missing or non-text arguments: {', '.join(missing)}"
        try:
            return shorten(getattr(self, name)(**{a: args[a] for a in TOOL_ARGS[name]}))
        except UnicodeDecodeError:
            return "Error: that is not a text file"
        except (OSError, ValueError) as e:
            return f"Error: {e}"

    def resolve(self, path):
        full = (self.root / path).resolve()
        if not full.is_relative_to(self.root):
            raise ValueError(f"{path} is outside the project folder")
        return full

    def walk(self, start):
        for folder, dirs, files in os.walk(start):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for name in sorted(files):
                yield Path(folder) / name

    def list_files(self, path):
        folder = self.resolve(path)
        if not folder.is_dir():
            raise ValueError(f"{path} is not a folder")
        return "\n".join(p.relative_to(self.root).as_posix()
                         for p in self.walk(folder)) or "(no files)"

    def read_file(self, path):
        return read_text(self.resolve(path)) or "(empty file)"

    def search(self, text):
        hits = []
        for p in self.walk(self.root):
            try:
                # resolve() refuses links that lead outside the project
                if self.resolve(p).stat().st_size > 1_000_000:
                    continue
                lines = read_text(p).splitlines()
            except (OSError, ValueError):   # includes binary files
                continue
            for n, line in enumerate(lines, 1):
                if text.lower() in line.lower():
                    hits.append(f"{p.relative_to(self.root).as_posix()}:{n}: {line.strip()[:200]}")
                    if len(hits) >= 100:
                        return "\n".join(hits + ["(stopped at 100 matches)"])
        return "\n".join(hits) or "(no matches)"

    def write_file(self, path, content):
        target = self.resolve(path)
        return self.save(target, read_text(target) if target.exists() else "", content)

    def edit_file(self, path, old_text, new_text):
        target = self.resolve(path)
        before = read_text(target)
        if "\r\n" in before:    # Windows line endings: match them
            old_text = old_text.replace("\r\n", "\n").replace("\n", "\r\n")
            new_text = new_text.replace("\r\n", "\n").replace("\n", "\r\n")
        count = before.count(old_text) if old_text else 0
        if count != 1:
            raise ValueError(f"old_text appears {count} times; it must appear exactly once")
        return self.save(target, before, before.replace(old_text, new_text))

    def save(self, target, before, after):
        name = target.relative_to(self.root).as_posix()
        if target.exists() and before == after:
            return "No change: the file already has that content"
        print(f"\n--- Change to {name} ---")
        for line in difflib.unified_diff(before.splitlines(), after.splitlines(),
                                         "before", "after", lineterm=""):
            print(line)
        if not self.allow_edits:
            answer = self.ask("Save this? [y]es / [n]o / [a]lways this session: ").strip().lower()
            if answer in ("a", "always"):
                self.allow_edits = True
            elif answer not in ("y", "yes"):
                return "The user said NO to this change. Ask what they want instead."
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="") as f:
            f.write(after)
        return f"Saved {name}"

    def run_command(self, command):
        print(f"\n--- Run command ---\n{command}")
        if self.ask("Run this? [y]es / [n]o: ").strip().lower() not in ("y", "yes"):
            return "The user said NO to this command. Ask what they want instead."
        windows = os.name == "nt"
        proc = subprocess.Popen(
            command, shell=True, cwd=self.root, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
            start_new_session=not windows)
        note = ""
        try:
            out, _ = proc.communicate(timeout=COMMAND_TIMEOUT)
        except BaseException as e:      # timeout or Ctrl+C: stop everything it started
            if windows:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                               capture_output=True)
            else:
                os.killpg(proc.pid, signal.SIGKILL)
            out, _ = proc.communicate()
            if not isinstance(e, subprocess.TimeoutExpired):
                raise
            note = f"\n(stopped after {COMMAND_TIMEOUT} seconds)"
        print(shorten(out, 3000))
        return f"Exit code {proc.returncode}{note}\n{out}"


def find_tool_calls(text):
    """Some small models write tool calls as plain JSON text. Pick those up too."""
    blocks = re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", text, re.S)
    if not blocks:
        whole = re.fullmatch(r"\s*(?:```(?:json)?\s*)?(\{.*\})\s*(?:```)?\s*", text, re.S)
        blocks = [whole.group(1)] if whole else []
    calls = []
    for block in blocks:
        try:
            data = json.loads(block)
        except ValueError:
            continue
        if isinstance(data, dict) and data.get("name") in TOOL_ARGS:
            calls.append({"function": {"name": data["name"],
                                       "arguments": data.get("arguments") or {}}})
    return calls


class Agent:
    def __init__(self, tools, model, url, context):
        self.tools, self.model, self.url, self.context = tools, model, url, context
        self.history = []

    def system_prompt(self):
        rules = RULES_FILE.read_text(encoding="utf-8") if RULES_FILE.exists() else ""
        return (
            "You are a coding assistant working on the user's computer.\n"
            f"Project folder: {self.tools.root}\nOperating system: {platform.system()}\n"
            "Use your tools to look at files, change them and run commands. Do the work "
            "with tools instead of only describing it. When finished, reply with a short "
            "summary and no tool call.\n\n"
            f"The user's rules, which you must always follow:\n{rules}")

    def trim(self):
        """Drop the oldest messages so the conversation fits the model's memory."""
        budget = self.context * 2   # characters; leaves room for rules, tools and the reply

        def size():
            return sum(len(json.dumps(m)) for m in self.history)
        while size() > budget:
            starts = [i for i, m in enumerate(self.history) if m["role"] == "user"]
            if len(starts) < 2:
                break
            del self.history[:starts[1]]
        # One long task on its own: blank out its oldest tool results, not the newest.
        for m in [m for m in self.history if m["role"] == "tool"][:-1]:
            if size() <= budget:
                break
            m["content"] = "(old output removed to save space)"

    def chat(self):
        """Send the conversation to the model, printing the reply as it arrives."""
        body = json.dumps({
            "model": self.model, "tools": TOOLS, "stream": True,
            "messages": [{"role": "system", "content": self.system_prompt()}] + self.history,
            "options": {"num_ctx": self.context}}).encode()
        request = urllib.request.Request(self.url + "/api/chat", body,
                                         {"Content-Type": "application/json"})
        text, calls, thinking = "", [], False
        with urllib.request.urlopen(request, timeout=900) as response:
            for line in response:
                data = json.loads(line)
                if "error" in data:
                    raise RuntimeError(data["error"])
                message = data.get("message", {})
                if message.get("thinking") and not thinking:
                    thinking = True
                    print("(thinking...)", flush=True)
                piece = message.get("content") or ""
                print(piece, end="", flush=True)
                text += piece
                calls += message.get("tool_calls") or []
        print()
        return text, calls or find_tool_calls(text)

    def send(self, user_text):
        self.history.append({"role": "user", "content": user_text})
        for _ in range(MAX_STEPS):
            self.trim()
            text, calls = self.chat()
            reply = {"role": "assistant", "content": text}
            if calls:
                reply["tool_calls"] = calls
            self.history.append(reply)
            if not calls:
                return
            for call in calls:
                name = call["function"]["name"]
                args = call["function"].get("arguments") or {}
                hint = args.get("path") or args.get("text") or "" if isinstance(args, dict) else ""
                print(f"[{name}] {hint}")
                result = self.tools.run(name, args)
                if result.startswith("Error:"):
                    print(result)
                self.history.append({"role": "tool", "tool_name": name, "content": result})
        print(f"(Stopped after {MAX_STEPS} steps. Say 'continue' to keep going.)")


def explain(error, model, url):
    if isinstance(error, urllib.error.HTTPError):
        detail = error.read().decode(errors="replace")
        if error.code == 404:
            return f"Model not found. Download it with:  ollama pull {model}\n{detail}"
        return f"Ollama returned an error: {detail}"
    if isinstance(error, urllib.error.URLError):
        return f"Can't reach Ollama at {url}. Is it installed and running? (https://ollama.com)"
    return f"Problem talking to the model: {error}"


def main():
    parser = argparse.ArgumentParser(description="Your own coding AI, running locally.")
    parser.add_argument("--folder", default=".", help="project folder to work in")
    parser.add_argument("--model", default="qwen3:8b", help="Ollama model name")
    parser.add_argument("--context", type=int, default=16384,
                        help="model memory in tokens; lower it if you run out of RAM")
    parser.add_argument("--url", default="http://localhost:11434", help="Ollama address")
    options = parser.parse_args()
    if not Path(options.folder).is_dir():
        parser.error(f"folder not found: {options.folder}")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    url = options.url.rstrip("/")
    agent = Agent(Tools(options.folder), options.model, url, options.context)
    print(f"Model:  {options.model}\nFolder: {agent.tools.root}\nRules:  {RULES_FILE}")
    print("Tell me what to code. /clear forgets the chat, /exit quits, Ctrl+C stops a reply.")
    while True:
        try:
            text = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if text == "/exit":
            return
        if text == "/clear":
            agent.history.clear()
            print("Chat cleared.")
            continue
        if not text:
            continue
        try:
            agent.send(text)
        except KeyboardInterrupt:
            print("\n(stopped)")
        except (OSError, ValueError, RuntimeError) as e:
            print(explain(e, options.model, url))


if __name__ == "__main__":
    main()
