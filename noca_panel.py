"""Native task console for NVIDIA NOCA. No shell interpolation."""

from core import RESOURCE_DIR
import re
import shutil
import uuid
from pathlib import Path
from PySide6.QtCore import QProcess, QTimer
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QPlainTextEdit,
    QFileDialog,
    QMessageBox,
    QLabel,
)


def arguments(action, sandbox, task, query="", request="", answer=""):
    if action == "list":
        return ["sandbox", "list"]
    if action == "version":
        return ["version"]

    def valid(value):
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}", value):
            raise ValueError("Проверьте имя sandbox, ID задачи и ID запроса.")
        return value

    op = {
        "resume": "start",
        "approve": "respond",
        "deny": "respond",
        "answer": "respond",
    }.get(action, action)
    if op not in ("start", "status", "events", "result", "stop", "respond"):
        raise ValueError("Неизвестная команда")
    args = ["task", op, valid(sandbox), "--task-id", valid(task)]
    if action == "start":
        if not query.strip():
            raise ValueError("Опишите задачу.")
        args += ["--query", query]
    if op == "respond":
        args += ["--request-id", valid(request)]
        if action == "answer":
            if not answer.strip():
                raise ValueError("Введите ответ.")
            args += ["--message", answer]
        else:
            args += ["--decision", action]
    return args


class NocaPanel(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Vector AI   /   NVIDIA NOCA")
        self.resize(790, 650)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "NVIDIA NOCA   /   Удалённая среда OpenShell  ·  Локальная папка не передаётся"
            )
        )
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.error)
        self.timer = QTimer(self, singleShot=True, interval=120000)
        self.timer.timeout.connect(self.timeout)
        self.cli = QLineEdit(shutil.which("noca") or "")
        self.cli.setPlaceholderText("Выберите исполняемый файл noca")
        self.sandbox = QLineEdit()
        self.sandbox.setPlaceholderText("docs-native")
        self.task = QLineEdit("vector-" + uuid.uuid4().hex[:10])
        self.query = QPlainTextEdit()
        self.query.setMaximumHeight(80)
        self.query.setPlaceholderText("Опишите задачу для связанной машины…")
        self.request = QLineEdit()
        self.request.setPlaceholderText("request-id из статуса")
        self.answer = QLineEdit()
        self.answer.setPlaceholderText("Ответ на вопрос агента")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(5000)
        self.log.setPlaceholderText(
            "Проверьте версию CLI и список сред. Первоначальная настройка — в NOCA.txt."
        )

        def row(*items):
            line = QHBoxLayout()
            for item in items:
                if isinstance(item, tuple):
                    name, action = item
                    b = QPushButton(name)
                    if action == "start":
                        b.setObjectName("WorkspacePrimary")
                    if callable(action):
                        b.clicked.connect(action)
                    else:
                        b.clicked.connect(lambda _, a=action: self.run(a))
                    line.addWidget(b)
                else:
                    line.addWidget(item)
            layout.addLayout(line)

        row(
            self.cli,
            ("Обзор…", self.choose),
            ("Версия", "version"),
            ("Среды", "list"),
            ("Справка", self.help),
        )
        row(
            QLabel("Sandbox"),
            self.sandbox,
            QLabel("Task ID"),
            self.task,
            ("Новый ID", self.reset),
        )
        layout.addWidget(self.query)
        row(
            ("Запустить", "start"),
            ("Статус", "status"),
            ("События", "events"),
            ("Результат", "result"),
            ("Стоп", "stop"),
        )
        layout.addWidget(self.log, 1)
        row(self.request, self.answer, ("Ответить", "answer"))
        row(("Разрешить", "approve"), ("Отклонить", "deny"), ("Продолжить", "resume"))

    def help(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("NOCA.txt")
        dialog.resize(730, 560)
        layout = QVBoxLayout(dialog)
        view = QPlainTextEdit()
        view.setReadOnly(True)
        layout.addWidget(view)
        try:
            view.setPlainText((RESOURCE_DIR / "NOCA.txt").read_text(encoding="utf-8"))
        except OSError as err:
            view.setPlainText(str(err))
        dialog.exec()

    def reset(self):
        self.task.setText("vector-" + uuid.uuid4().hex[:10])
        self.query.clear()
        self.request.clear()
        self.answer.clear()

    def choose(self):
        filename, _ = QFileDialog.getOpenFileName(self, "NVIDIA NOCA CLI")
        if filename:
            self.cli.setText(filename)

    def run(self, action):
        if self.process.state() != QProcess.NotRunning:
            return
        cli = Path(self.cli.text().strip())
        if (
            not cli.is_absolute()
            or not cli.is_file()
            or cli.suffix.lower() in (".cmd", ".bat")
        ):
            self.log.appendPlainText(
                "Укажите полный путь к официальному бинарному файлу NOCA. См. NOCA.txt."
            )
            return
        try:
            args = arguments(
                action,
                self.sandbox.text().strip(),
                self.task.text().strip(),
                self.query.toPlainText(),
                self.request.text().strip(),
                self.answer.text(),
            )
        except ValueError as e:
            self.log.appendPlainText(str(e))
            return
        if (
            action == "approve"
            and QMessageBox.question(
                self,
                "NOCA",
                "Разрешить действие после проверки статуса?\n" + " ".join(args),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return
        self.log.appendPlainText("\n› " + action + "  " + self.task.text())
        self.setEnabled(False)
        self.timer.start()
        self.process.start(str(cli), args)

    def read(self):
        self.log.appendPlainText(
            bytes(self.process.readAllStandardOutput())
            .decode("utf-8", "replace")
            .rstrip()
        )

    def timeout(self):
        self.process.kill()
        self.log.appendPlainText(
            "Тайм-аут CLI. Удалённая задача может продолжаться — проверьте статус."
        )

    def error(self, code):
        self.log.appendPlainText(self.process.errorString())
        if code == QProcess.FailedToStart:
            self.timer.stop()
            self.setEnabled(True)

    def finished(self, code, status):
        self.timer.stop()
        self.setEnabled(True)
        self.log.appendPlainText(f"CLI · код {code}")

    def reject(self):
        if self.process.state() == QProcess.NotRunning:
            super().reject()
