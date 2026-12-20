from PySide6.QtCore import Qt, QPointF, QRectF, QSize
from PySide6.QtGui import (
    QPainter,
    QRadialGradient,
    QLinearGradient,
    QPolygonF,
    QColor,
    QPixmap,
    QIcon,
    QPen,
    QPainterPath,
    QFontDatabase,
    QTextCharFormat,
    QSyntaxHighlighter,
)
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QDialog,
    QPlainTextEdit,
    QSizePolicy,
)


def mark(size):
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 50, size / 50)
    p.setPen(Qt.NoPen)

    def face(points, a, b):
        g = QLinearGradient(20, 15, 61, 88)
        g.setColorAt(0, QColor(a))
        g.setColorAt(1, QColor(b))
        p.setBrush(g)
        p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    face([(3, 16), (33, 16), (63, 76), (52, 94), (40, 90)], "#9eedff", "#3451ec")
    face([(33, 16), (63, 76), (52, 94), (46, 66)], "#598aff", "#222d89")
    face([(40, 90), (73, 10), (98, 10), (60, 90), (52, 94)], "#e3d4ff", "#7360ff")
    face([(73, 10), (98, 10), (47, 89)], "#e4dfff", "#928aff")
    p.end()
    pm.setDevicePixelRatio(2)
    return pm


PATHS = {
    "send": [[(5, 12), (12, 5), (19, 12)], [(12, 6), (12, 20)]],
    "folder": [[(2, 6), (2, 19), (22, 19), (22, 7), (12, 7), (10, 4), (2, 4), (2, 6)]],
    "image": [
        [(3, 3), (21, 3), (21, 21), (3, 21), (3, 3)],
        [(3, 17), (9, 11), (14, 16), (17, 13), (21, 17)],
    ],
    "trash": [
        [(3, 6), (21, 6)],
        [(6, 7), (7, 21), (17, 21), (18, 7)],
        [(9, 6), (9, 3), (15, 3), (15, 6)],
        [(10, 10), (10, 17)],
        [(14, 10), (14, 17)],
    ],
    "spark": [
        [
            (10, 3),
            (12.5, 10),
            (19, 12.5),
            (12.5, 15),
            (10, 22),
            (7.5, 15),
            (1, 12.5),
            (7.5, 10),
            (10, 3),
        ],
        [(19, 1), (19, 7)],
        [(16, 4), (22, 4)],
    ],
    "screen": [
        [(2, 4), (22, 4), (22, 17), (2, 17), (2, 4)],
        [(8, 21), (16, 21)],
        [(12, 17), (12, 21)],
    ],
    "chat": [
        [(3, 4), (21, 4), (21, 17), (10, 17), (4, 21), (4, 17), (3, 17), (3, 4)],
        [(8, 9), (16, 9)],
        [(8, 12), (13, 12)],
    ],
    "code": [
        [(7, 7), (2, 12), (7, 17)],
        [(17, 7), (22, 12), (17, 17)],
        [(14, 3), (10, 21)],
    ],
    "stop": [[(6, 6), (18, 6), (18, 18), (6, 18), (6, 6)]],
    "next": [[(6, 12), (18, 12)], [(13, 7), (18, 12), (13, 17)]],
    "pen": [
        [(4, 16), (16, 4), (20, 8), (8, 20), (3, 21), (4, 16)],
        [(13, 7), (17, 11)],
    ],
    "layers": [
        [(2, 8), (12, 3), (22, 8), (12, 13), (2, 8)],
        [(2, 12), (12, 17), (22, 12)],
        [(2, 16), (12, 21), (22, 16)],
    ],
}


def glyph(name, color, size=18):
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 12, size / 12)
    p.setPen(QPen(QColor(color), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    for line in PATHS[name]:
        p.drawPolyline(QPolygonF([QPointF(*xy) for xy in line]))
    if name == "image":
        p.drawEllipse(QPointF(15, 8), 1.4, 1.4)
    p.end()
    pm.setDevicePixelRatio(2)
    return QIcon(pm)


class Welcome(QWidget):
    def __init__(self, window):
        super().__init__(window.history.viewport())
        self.window = window
        self.setObjectName("Welcome")
        box = QVBoxLayout(self)
        box.setSpacing(10)
        box.setContentsMargins(12, 0, 12, 0)
        box.addStretch(3)
        self.logo = QLabel()
        self.logo.setPixmap(mark(78))
        box.addWidget(self.logo, 0, Qt.AlignCenter)
        self.title = QLabel()
        box.addWidget(self.title, 0, Qt.AlignCenter)
        self.hint = QLabel()
        box.addWidget(self.hint, 0, Qt.AlignCenter)
        box.addSpacing(14)
        self.cards = []
        for i, (name, color) in enumerate(
            [("code", "#879eff"), ("pen", "#c397ff"), ("spark", "#45cbb7")]
        ):
            button = QPushButton()
            button.setObjectName("Suggestion")
            button.setMaximumWidth(410)
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            button.setIcon(glyph(name, color, 22))
            button.setIconSize(QSize(22, 22))
            row = QHBoxLayout(button)
            row.addStretch()
            arrow = QLabel()
            arrow.setPixmap(glyph("next", "#8791ad").pixmap(18, 18))
            row.addWidget(arrow)
            button.clicked.connect(lambda _, index=i: self.choose(index))
            box.addWidget(button, 0, Qt.AlignHCenter)
            self.cards.append(button)
        box.addStretch(4)

    def refresh(self):
        w = self.window
        ru = w.config["ui"]["language"] == "ru"
        agent = w.agent_button.isChecked()
        self.title.setText(
            ("С чего начнём?" if ru else "Where shall we start?")
            if not agent
            else ("Работа с проектом" if ru else "Project workspace")
        )
        self.hint.setText(
            (
                "Задайте вопрос или выберите действие"
                if ru
                else "Ask anything or choose an action"
            )
            if not agent
            else (
                "Правки только после подтверждения"
                if ru
                else "Review changes before saving"
            )
        )
        if agent:
            choices = (
                [
                    (
                        "Изучить структуру проекта",
                        "Объясни структуру проекта и покажи основные точки входа.",
                    ),
                    ("Найти причину ошибки", "Помоги найти причину ошибки: "),
                    (
                        "Создать документацию",
                        "Подготовь документацию по запуску проекта в файле QUICKSTART.md.",
                    ),
                ]
                if ru
                else [
                    (
                        "Explore repository",
                        "Explain the project structure and entry points.",
                    ),
                    ("Trace an error", "Help me troubleshoot: "),
                    (
                        "Write documentation",
                        "Prepare a QUICKSTART.md for this project.",
                    ),
                ]
            )
        else:
            choices = (
                [
                    ("Разобрать код", "Объясни, как работает этот код:\n"),
                    ("Написать текст", "Помоги написать текст на тему: "),
                    ("Придумать идеи", "Предложи пять необычных идей для "),
                ]
                if ru
                else [
                    ("Explain code", "Explain this code:\n"),
                    ("Write a draft", "Help me write about "),
                    ("Brainstorm ideas", "Suggest five fresh ideas for "),
                ]
            )
        self.prompts = [v for _, v in choices]
        for b, (label, _) in zip(self.cards, choices):
            b.setText("   " + label)
        self.fit()

    def fit(self):
        viewport = self.parentWidget()
        h = viewport.height()
        width = viewport.width()
        for card in self.cards:
            card.setFixedWidth(max(1, min(410, width - 28)))
        self.logo.setVisible(h > 350)
        self.hint.setVisible(h > 275)
        self.setGeometry((viewport.width() - width) // 2, 0, width, h)
        self.setVisible(
            h > 225
            and width > 300
            and not (self.window.current_chat_data or {}).get("messages")
        )

    def paintEvent(self, event):
        if not self.logo.isVisible():
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        x, y = self.width() / 2, self.logo.geometry().center().y()
        g = QRadialGradient(QPointF(x, y), 220)
        g.setColorAt(0, QColor(101, 104, 255, 52))
        g.setColorAt(1, QColor(101, 104, 255, 0))
        p.fillRect(self.rect(), g)
        for side in (-1, 1):
            p.save()
            p.translate(x, y)
            p.scale(side, 1)
            fade = QLinearGradient(36, 0, x, 0)
            color = "128,148,255" if side < 0 else "166,130,255"
            r, g, b = map(int, color.split(","))
            fade.setColorAt(0, QColor(r, g, b, 0))
            fade.setColorAt(0.55, QColor(r, g, b, 57))
            fade.setColorAt(1, QColor(r, g, b, 0))
            p.setPen(QPen(fade, 1))
            for i in range(15):
                path = QPainterPath(QPointF(36, 0))
                path.cubicTo(
                    x * 0.42,
                    side * (70 - i * 4),
                    x * 0.65,
                    side * (-145 + i * 15),
                    x,
                    side * (80 - i * 8),
                )
                p.drawPath(path)
            p.restore()
        p.end()

    def choose(self, index):
        field = self.window.input_field
        if not field.text().strip():
            field.insertPlainText(self.prompts[index])
        field.setFocus()


class PatchColors(QSyntaxHighlighter):
    def highlightBlock(self, text):
        color = {"+": "#5fdaa7", "-": "#ff869c", "@": "#93a7ff"}.get(text[:1])
        if color:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            self.setFormat(0, len(text), fmt)


def review(parent, path, diff):
    dialog = QDialog(parent)
    dialog.resize(850, 600)
    dialog.setWindowTitle("Vector AI   /   Проверка правки")
    box = QVBoxLayout(dialog)
    label = QLabel(path)
    label.setTextFormat(Qt.PlainText)
    label.setWordWrap(True)
    box.addWidget(label)
    view = QPlainTextEdit()
    view.setReadOnly(True)
    view.setStyleSheet("background:#121522;color:#eceef8;")
    view.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    colors = PatchColors(view.document())
    view.setPlainText(diff)
    box.addWidget(view)
    row = QHBoxLayout()
    row.addStretch()
    box.addLayout(row)
    reject = QPushButton("Отклонить")
    reject.clicked.connect(dialog.reject)
    reject.setDefault(True)
    row.addWidget(reject)
    accept = QPushButton("Применить")
    accept.setObjectName("WorkspacePrimary")
    accept.setAutoDefault(False)
    accept.clicked.connect(dialog.accept)
    row.addWidget(accept)
    return dialog.exec() == QDialog.Accepted
