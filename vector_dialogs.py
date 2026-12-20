"""Modern themed dialogs, inline flowchart block popover, and categorized Settings."""
from __future__ import annotations

import copy

from PySide6.QtCore import QDateTime, QPoint, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout, QButtonGroup, QCheckBox, QColorDialog, QComboBox, QDateTimeEdit, QDialog,
    QGraphicsDropShadowEffect,
    QFormLayout, QFrame, QGraphicsPixmapItem, QGraphicsScene, QGraphicsView,
    QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QPlainTextEdit, QPushButton, QRadioButton, QScrollArea,
    QSlider, QSpinBox, QStackedWidget, QToolButton, QVBoxLayout,
    QWidget,
)

from vector_style.design_system import tokens, workspace_stylesheet
from vector_style.icons import icon as vec_icon


def _is_ru(host=None) -> bool:
    if host is not None and hasattr(host, "_is_ru"):
        return bool(host._is_ru())
    try:
        import gui
        return getattr(gui, "ui_language", "ru") == "ru"
    except Exception:
        return True


def _t(ru: str, en: str) -> str:
    return ru if _is_ru() else en


def dialog_stylesheet(extra: str = "") -> str:
    """Workspace QSS plus the rules of the themed dialog shell."""
    t = tokens()
    return workspace_stylesheet() + f"""
    QDialog {{ background: transparent; }}
    QFrame#ThemedShell {{
        background: {t['bg']};
        border: 1px solid {t['border_strong']};
        border-radius: 14px;
    }}
    QFrame#ThemedBody {{
        background: transparent;
        border: none;
    }}
    QFrame#ThemedHeader {{
        background: {t['surface']};
        border-bottom: 1px solid {t['border']};
        border-top-left-radius: 13px;
        border-top-right-radius: 13px;
    }}
    QFrame#ThemedFooter {{
        background: {t['surface']};
        border-top: 1px solid {t['border']};
        border-bottom-left-radius: 13px;
        border-bottom-right-radius: 13px;
    }}
    QLabel#ThemedTitle {{
        color: {t['text']};
        font-size: 12.5pt;
        font-weight: 700;
    }}
    QLabel#ThemedSubtitle {{
        color: {t['muted']};
        font-size: 9pt;
    }}
    QToolButton#ThemedClose {{
        background: transparent;
        border: none;
        border-radius: 8px;
    }}
    QToolButton#ThemedClose:hover {{
        background: {t['danger_soft']};
    }}
    QToolButton#ColorSwatch {{
        border: 2px solid transparent;
        border-radius: 7px;
    }}
    QToolButton#ColorSwatch:hover {{
        border-color: {t['text']};
    }}
    QToolButton#ColorSwatch[selected="true"] {{
        border-color: {t['text']};
    }}
    {extra}
"""


class ThemedDialog(QDialog):
    """Frameless dialog shell in the application theme.

    Native window frames ignore the theme, so every dialog shares this shell: a token-coloured
    title bar (icon, title, optional subtitle, close), a rounded body and a footer for buttons.
    Subclasses fill ``body_layout`` and add buttons with ``add_button``.
    """

    # Room around the shell for the drop shadow (the window itself is translucent).
    MARGINS = (18, 14, 18, 22)

    def __init__(self, parent=None, title="", *, icon_name="", subtitle="", width=480, height=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setModal(True)
        self.setAccessibleName(title)
        self._drag_pos = None
        self._t = tokens()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(*self.MARGINS)
        self.shell = QFrame(objectName="ThemedShell")
        outer.addWidget(self.shell)
        shadow = QGraphicsDropShadowEffect(self.shell)
        shadow.setBlurRadius(36)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(15, 23, 42, 70) if self._t.get("is_light") == "true" else QColor(0, 0, 0, 150))
        self.shell.setGraphicsEffect(shadow)
        shell_layout = QVBoxLayout(self.shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)

        self.header = QFrame(objectName="ThemedHeader")
        self.header.setFixedHeight(56)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(18, 0, 10, 0)
        header_layout.setSpacing(10)
        self.header_icon = QLabel()
        self.header_icon.setAlignment(Qt.AlignCenter)
        self.header_icon.setFixedSize(30, 30)
        self.set_icon(icon_name)
        header_layout.addWidget(self.header_icon)
        titles = QVBoxLayout()
        titles.setContentsMargins(0, 0, 0, 0)
        titles.setSpacing(1)
        self.title_label = QLabel(title, objectName="ThemedTitle")
        titles.addWidget(self.title_label)
        self.subtitle_label = QLabel(subtitle, objectName="ThemedSubtitle")
        self.subtitle_label.setVisible(bool(subtitle))
        titles.addWidget(self.subtitle_label)
        header_layout.addLayout(titles, 1)
        self.header_tools = QHBoxLayout()
        self.header_tools.setSpacing(6)
        header_layout.addLayout(self.header_tools)
        self.close_button = QToolButton(objectName="ThemedClose")
        self.close_button.setIcon(vec_icon("close", self._t["muted"], 14))
        self.close_button.setIconSize(QSize(14, 14))
        self.close_button.setFixedSize(32, 28)
        self.close_button.setCursor(Qt.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.NoFocus)
        self.close_button.setToolTip(_t("Закрыть", "Close"))
        self.close_button.clicked.connect(self.reject)
        header_layout.addWidget(self.close_button)
        shell_layout.addWidget(self.header)

        self.body = QFrame(objectName="ThemedBody")
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(20, 16, 20, 14)
        self.body_layout.setSpacing(12)
        shell_layout.addWidget(self.body, 1)

        self.footer = QFrame(objectName="ThemedFooter")
        self.footer_layout = QHBoxLayout(self.footer)
        self.footer_layout.setContentsMargins(16, 10, 16, 12)
        self.footer_layout.setSpacing(8)
        self.footer_layout.addStretch(1)
        self.footer.hide()
        shell_layout.addWidget(self.footer)

        self.setStyleSheet(dialog_stylesheet())
        self.setMinimumWidth(width + self.MARGINS[0] + self.MARGINS[2])
        if height:
            self.resize(width + self.MARGINS[0] + self.MARGINS[2], height + self.MARGINS[1] + self.MARGINS[3])

    def set_icon(self, name: str):
        if not name:
            self.header_icon.hide()
            return
        self.header_icon.setStyleSheet(f"background: {self._t['accent_soft']}; border-radius: 8px;")
        self.header_icon.setPixmap(vec_icon(name, self._t["accent"], 16).pixmap(16, 16))
        self.header_icon.show()

    def set_subtitle(self, text: str):
        self.subtitle_label.setText(text)
        self.subtitle_label.setVisible(bool(text))

    def add_button(self, text, role="secondary", slot=None, *, default=False, left=False, tooltip=""):
        btn = QPushButton(text)
        btn.setObjectName({"primary": "WorkspacePrimary", "danger": "WorkspaceDanger"}.get(role, "WorkspaceSecondary"))
        btn.setCursor(Qt.PointingHandCursor)
        if tooltip:
            btn.setToolTip(tooltip)
        if slot is not None:
            btn.clicked.connect(lambda _checked=False, target=slot: target())
        if left:
            self.footer_layout.insertWidget(0, btn)
        else:
            self.footer_layout.addWidget(btn)
        if default:
            btn.setDefault(True)
        self.footer.show()
        return btn

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.header.underMouse():
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

