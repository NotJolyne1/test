"""Run with:  python -m unittest   (uses a fake model, so Ollama is not needed)"""
import contextlib
import io
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

import agent


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "project"
        self.dir.mkdir()
        self.answers, self.asked = [], []
        self.tools = agent.Tools(self.dir, ask=self.ask)
        quiet = contextlib.redirect_stdout(io.StringIO())
        self.out = quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)

    def ask(self, question):
        self.asked.append(question)
        return self.answers.pop(0)


class ToolTests(Base):
    def test_write_needs_approval(self):
        self.answers = ["n", "y"]
        args = {"path": "sub/a.txt", "content": "hi"}
        self.assertIn("said NO", self.tools.run("write_file", args))
        self.assertFalse((self.dir / "sub").exists())
        self.tools.run("write_file", args)
        self.assertEqual((self.dir / "sub/a.txt").read_text(), "hi")

    def test_always_covers_edits_but_not_commands(self):
        self.answers = ["a", "n"]
        self.tools.run("write_file", {"path": "a", "content": "1"})
        self.tools.run("write_file", {"path": "b", "content": "2"})
        self.assertIn("said NO", self.tools.run("run_command", {"command": "echo hi"}))
        self.assertEqual(len(self.asked), 2)

    def test_cannot_leave_folder(self):
        outside = self.dir.parent / "secret.txt"
        outside.write_text("secret")
        for path in ("../secret.txt", str(outside)):
            self.assertIn("outside", self.tools.run("read_file", {"path": path}))
            self.assertIn("outside", self.tools.run("write_file", {"path": path, "content": "x"}))
        self.assertEqual(outside.read_text(), "secret")

    def test_edit_keeps_windows_line_endings(self):
        (self.dir / "a").write_bytes(b"one\r\ntwo\r\nthree\r\n")
        self.answers = ["y"]
        self.tools.run("edit_file", {"path": "a", "old_text": "one\ntwo", "new_text": "1\n2"})
        self.assertEqual((self.dir / "a").read_bytes(), b"1\r\n2\r\nthree\r\n")

    def test_edit_must_match_once(self):
        (self.dir / "a").write_text("x x")
        for old in ("x", "missing", ""):
            result = self.tools.run("edit_file", {"path": "a", "old_text": old, "new_text": "y"})
            self.assertTrue(result.startswith("Error"), result)

    def test_command_result_and_timeout(self):
        self.answers = ["y", "y"]
        self.assertIn("Exit code 3", self.tools.run("run_command", {"command": "exit 3"}))
        with mock.patch.object(agent, "COMMAND_TIMEOUT", 0.5):
            result = self.tools.run("run_command", {
                "command": 'python -c "import time; time.sleep(20)" || python3 -c "import time; time.sleep(20)"'})
        self.assertIn("stopped after", result)

    def test_search_and_bad_calls(self):
        (self.dir / "a.py").write_text("x\nHello\n")
        (self.dir / "b.bin").write_bytes(b"\xff\xfehello")
        self.assertEqual(self.tools.run("search", {"text": "hello"}), "a.py:2: Hello")
        for name, args in (("nope", {}), ("read_file", {}), ("read_file", "x"),
                           ("read_file", {"path": "gone"}), ("read_file", {"path": "b.bin"})):
            self.assertTrue(self.tools.run(name, args).startswith("Error"))


class AgentTests(Base):
    def serve(self, replies):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.end_headers()
                for message in replies.pop(0):
                    self.wfile.write(json.dumps({"message": message}).encode() + b"\n")

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        return agent.Agent(self.tools, "fake", url, 16384), requests

    def test_full_turn(self):
        call = {"function": {"name": "write_file",
                             "arguments": {"path": "hi.py", "content": "print('hi')\n"}}}
        bot, requests = self.serve([
            [{"thinking": "hmm"}, {"content": "", "tool_calls": [call]}],
            [{"content": "All "}, {"content": "done"}]])
        self.answers = ["y"]
        with tempfile.TemporaryDirectory() as d:
            rules = Path(d) / "rules.md"
            rules.write_text("- Always say banana")
            with mock.patch.object(agent, "RULES_FILE", rules):
                bot.send("make hi.py")
        self.assertEqual((self.dir / "hi.py").read_text(), "print('hi')\n")
        self.assertIn("banana", requests[0]["messages"][0]["content"])
        self.assertEqual(requests[1]["messages"][-1]["content"], "Saved hi.py")
        self.assertEqual(bot.history[-1]["content"], "All done")

    def test_tool_call_written_as_text(self):
        raw = '{"name": "read_file", "arguments": {"path": "a"}}'
        for text in (raw, f"```json\n{raw}\n```", f"ok <tool_call>{raw}</tool_call>"):
            self.assertEqual(agent.find_tool_calls(text)[0]["function"]["name"], "read_file")
        self.assertEqual(agent.find_tool_calls('Use {"name": "read_file"} like this'), [])

    def test_trim_keeps_newest(self):
        bot = agent.Agent(self.tools, "fake", "", 500)
        bot.history = [{"role": "user", "content": "old" * 400},
                       {"role": "user", "content": "new"},
                       {"role": "tool", "content": "x" * 900},
                       {"role": "tool", "content": "y" * 900}]
        bot.trim()
        self.assertEqual(bot.history[0]["content"], "new")
        self.assertIn("removed", bot.history[1]["content"])
        self.assertEqual(bot.history[2]["content"], "y" * 900)


if __name__ == "__main__":
    unittest.main()
