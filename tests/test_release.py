"""Run with: QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests"""

import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_TEMP = tempfile.TemporaryDirectory()
os.environ["VECTORAI_DATA_DIR"] = _TEMP.name

import core
import gui
from PySide6.QtWidgets import QApplication


class MemoryCredentialStore:
    def __init__(self):
        self.value = None

    def get_password(self, service, account):
        return self.value

    def set_password(self, service, account, value):
        self.value = value

    def delete_password(self, service, account):
        self.value = None


class LocalOllama(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    responses = []
    requests = []

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.end_headers()
        if self.path == "/api/show":
            self.wfile.write(b'{"capabilities":["completion"]}')
            return
        self.requests.append(payload)
        for part in self.responses.pop(0):
            self.wfile.write(
                json.dumps({"message": {"content": part}}).encode() + b"\n"
            )

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"models": [{"name": "sample:latest"}]}).encode())


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.server = HTTPServer(("127.0.0.1", 0), LocalOllama)
        cls.server_thread = threading.Thread(
            target=cls.server.serve_forever, daemon=True
        )
        cls.server_thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        _TEMP.cleanup()

    def test_data_directory_override(self):
        self.assertEqual(core.BASE_DIR, Path(_TEMP.name))

    def test_credential_store_is_separate_from_config(self):
        store = MemoryCredentialStore()
        with mock.patch.object(
            core, "_credential_store", return_value=store
        ), mock.patch.dict(os.environ, {}, clear=True):
            core.set_openrouter_key("fake-test-key")
            self.assertEqual(core.get_openrouter_key(), "fake-test-key")
            core.save_config(core.load_config())
            self.assertNotIn(
                "fake-test-key", core.CONFIG_FILE.read_text(encoding="utf-8")
            )
            core.clear_openrouter_key()
            self.assertIsNone(core.get_openrouter_key())

    def test_model_discovery_keeps_selection_and_adds_model(self):
        window = gui.ChatWindow()
        window.create_new_chat()
        window.config["ollama_url"] = f"http://127.0.0.1:{self.server.server_port}"
        selected = window.current_model_key
        window.auto_discover_ollama()
        until = time.monotonic() + 5
        while window._ollama_thread and time.monotonic() < until:
            self.app.processEvents()
            time.sleep(0.01)
        self.assertIsNone(window._ollama_thread)
        self.assertIn("ollama:sample:latest", window.config["models"])
        self.assertEqual(window.current_model_key, selected)
        window.ollama_refresh_timer.stop()
        window.close()
        self.app.processEvents()

    def wait_for_response(self, window):
        until = time.monotonic() + 5
        while window._active_thread and time.monotonic() < until:
            self.app.processEvents()
            time.sleep(0.005)
        self.assertIsNone(window._active_thread)
        self.assertTrue(window.send_button.isEnabled())

    @mock.patch.object(gui.QMessageBox, "warning")
    def test_chat_and_project_stream(self, warning):
        from PySide6.QtTest import QTest

        window = gui.ChatWindow()
        window.create_new_chat()
        window.config["ollama_url"] = f"http://127.0.0.1:{self.server.server_port}"
        window.current_model_key = "test"
        window.config["models"]["test"] = {"provider": "ollama", "id": "test"}
        LocalOllama.responses = [["При", "вет"], ["Второй ответ"]]
        window.input_field.setPlainText("Один")
        QTest.keyClick(window.input_field, gui.Qt.Key_Return)
        self.wait_for_response(window)
        window.input_field.setPlainText("Два")
        window.send_button.click()
        self.wait_for_response(window)
        warning.assert_not_called()
        self.assertEqual(
            [
                m["content"]
                for m in core.load_chat(window.current_chat_file)["messages"]
            ],
            ["Один", "Привет", "Два", "Второй ответ"],
        )
        self.assertEqual(LocalOllama.requests[-1]["messages"][-2]["content"], "Привет")
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "main.py"
            src.write_text("a=1")
            window.projects[window.current_chat_file] = Path(folder)
            window.mode(True)
            commands = [
                dict(tool="plan", text="Поменять число"),
                dict(tool="search", query="a="),
                dict(tool="read", path="main.py"),
                dict(tool="replace", path="main.py", old="a=1", text="a=2"),
                dict(tool="finish", text="Готово"),
            ]
            LocalOllama.responses = [[json.dumps(cmd)] for cmd in commands]
            with mock.patch.object(
                gui.NativeMessage, "exec", return_value=gui.NativeMessage.Yes
            ), mock.patch.object(gui, "review", return_value=True) as review:
                window.input_field.setPlainText("Измени число")
                window.send_button.click()
                self.wait_for_response(window)
                warning.assert_not_called()
                review.assert_called_once()
                self.assertIn("+a=2", review.call_args.args[2])
                self.assertEqual(src.read_text(), "a=2")
                self.assertIn(
                    "Готово", window.current_chat_data["messages"][-1]["content"]
                )
            window.chat_button.click()
            self.assertFalse(window.agent_button.isChecked())
        window.close()

    def test_stop_request(self):
        def generate(c, i, m, stop, t):
            yield "answer", "partial"
            stop.wait(2)

        w = gui.ChatWindow()
        w.create_new_chat()
        with mock.patch.object(gui, "stream_model", generate):
            w.input_field.setPlainText("Hello")
            w.send_button.click()
            w.stop_button.click()
            self.wait_for_response(w)
            self.assertTrue(w.current_chat_data["messages"][-1]["interrupted"])
        w.close()

    def test_review_and_boundaries(self):
        from project_agent import Workspace

        stop = threading.Event()
        with tempfile.TemporaryDirectory() as folder:
            ws = Workspace(folder)
            for bad in [
                "../outside.txt",
                "/outside.txt",
                ".env",
                ".git/info.txt",
                "x:foo.py",
                "credentials.json",
                "link/../../x.py",
            ]:
                with self.assertRaises(ValueError):
                    ws.path(bad)
            create = dict(tool="create", path="a.txt", text="ok")
            self.assertEqual(ws.edit(create, lambda *_: False, stop), "declined")
            self.assertFalse((ws.root / "a.txt").exists())
            self.assertEqual(ws.edit(create, lambda *_: True, stop), "saved")

            def alter(*args):
                (ws.root / "a.txt").write_text("parallel")
                return True

            with self.assertRaises(ValueError):
                ws.edit(
                    dict(tool="replace", path="a.txt", old="ok", text="new"),
                    alter,
                    stop,
                )
            self.assertEqual(ws.read("a.txt"), "parallel")
            if os.name != "nt":
                (ws.root / "link.txt").symlink_to(ws.root / "a.txt")
                with self.assertRaises(ValueError):
                    ws.read("link.txt")

    def test_noca_actions(self):
        from noca_panel import arguments

        query = "Hello; --approve-tools"
        self.assertEqual(
            arguments("start", "demo", "abc", query),
            ["task", "start", "demo", "--task-id", "abc", "--query", query],
        )
        self.assertNotIn("--query", arguments("resume", "demo", "abc", query))
        self.assertEqual(
            arguments("deny", "demo", "abc", request="1")[-2:], ["--decision", "deny"]
        )
        with self.assertRaises(ValueError):
            arguments("status", "--bad", "a")
        w = gui.ChatWindow()
        w.open_noca()
        w.noca_panel.close()
        self.assertTrue(w.close())

    def test_markdown_extensions_are_available(self):
        import markdown

        output = markdown.markdown(
            "**hello**", extensions=["fenced_code", "tables", "sane_lists", "nl2br"]
        )
        self.assertIn("<strong>hello</strong>", output)


if __name__ == "__main__":
    unittest.main()
