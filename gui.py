from agent_widgets import Welcome, glyph, mark, review
from noca_panel import NocaPanel
from project_agent import Workspace, run_project
from PySide6.QtCore import QSize, QProcess
from PySide6.QtWidgets import QFileDialog as NativeFolderDialog, QMessageBox as NativeMessage
import json
import os
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QSplitter,
    QLabel,
    QMessageBox,
    QAbstractItemView,
    QInputDialog,
    QDialog,
    QDialogButtonBox,
    QComboBox,
    QSpinBox,
    QFormLayout,
    QFileDialog,
    QSizeGrip, QTextBrowser,
    QTabWidget, QTabBar, QPlainTextEdit,
)
from PySide6.QtCore import Qt, QPoint, QThread, Signal, QObject, QEvent, QTimer
from PySide6.QtGui import QFont
import threading
import time
from datetime import datetime, timezone
import uuid
import copy
from core import stream_model, ollama_list, RESOURCE_DIR, set_openrouter_key, clear_openrouter_key
from vector_theme import stylesheet as reference_stylesheet
from vector_dialogs import ThemedDialog
from vector_components import DividerSplitter, StyledMessageBox, StyledInputDialog, StyledFileDialog
from vector_style.icons import icon as vector_icon
QMessageBox = StyledMessageBox
QInputDialog = StyledInputDialog
QFileDialog = StyledFileDialog

from core import (
    CHATS_DIR,
    init_project,
    load_chat,
    save_chat,
    add_message,
    trim_messages,
    build_messages,
    get_client,
    ask_model,
    auto_title_from_message,
    rename_chat,
    pretty_name,
    save_config,
)

BASE_DIR = RESOURCE_DIR
INFO_FILE = RESOURCE_DIR / "info.txt"

# -----------------------------
# Локализация
# -----------------------------

STRINGS = {
    "ru": {
        "app_title": "Vector AI",
        "chats_title": "Список чатов",
        "no_chat": "Нет выбранного чата",
        "btn_new_chat": "+ Новый чат",
        "btn_delete_chat": "Удалить чат",
        "btn_settings": "Настройки",
        "models_title": "Модели",
        "btn_add_model": "+ Модель",
        "btn_delete_model": "Удалить модель",
        "prompts_title": "Промпты",
        "btn_add_prompt": "+ Промпт",
        "btn_delete_prompt": "Удалить промпт",
        "input_placeholder": "Напиши сообщение или команду и нажми Enter...",
        "btn_send": "Отправить",
        "settings_title": "Настройки",
        "settings_language": "Язык интерфейса:",
        "settings_palette": "Палитра:",
        "settings_wallpaper": "Обои:",
        "settings_choose_wallpaper": "Выбрать картинку...",
        "settings_clear_wallpaper": "Убрать обои",
        "settings_font_size": "Размер шрифта:",
        "settings_opacity": "Прозрачность панелей (%):",
        "settings_default_model": "Модель по умолчанию:",
        "settings_default_prompt": "Промпт по умолчанию:",
        "settings_max_history": "Макс. сообщений в истории:",
        "lang_ru": "Русский",
        "lang_en": "English",
        "palette_blue_neon": "Синяя неоновая",
        "palette_purple_neon": "Фиолетовая неоновая",
        "palette_teal_neon": "Бирюзовая неоновая",
        "palette_pink_cyan": "Розово-голубая",
        "palette_amber": "Тёплый неон",
        "wallpaper_none": "Без обоев",
        "system_prefix": "Система",
        "you_prefix": "Вы",
        "bot_prefix": "Бот",
        "rename_chat_title": "Переименование чата",
        "rename_chat_label": "Новое название:",
        "error": "Ошибка",
        "error_load_chat": "Не удалось загрузить чат.",
        "error_fields_required": "Все поля должны быть заполнены.",
        "error_prompt_fields_required": "Короткое имя и название должны быть заполнены.",
        "cannot_delete_default_model": "Нельзя удалить модель по умолчанию.",
        "cannot_delete_default_prompt": "Нельзя удалить промпт по умолчанию.",
        "delete_model_title": "Удалить модель",
        "delete_model_question": "Удалить модель '{name}'?",
        "delete_prompt_title": "Удалить промпт",
        "delete_prompt_question": "Удалить промпт '{name}'?",
        "delete_chat_title": "Удалить чат",
        "delete_chat_question": "Удалить чат '{name}'?",
        "chat_cleared_question": "Полностью очистить историю этого чата?",
        "chat_cleared_title": "Очистить чат",
        "settings_updated": "Настройки обновлены.",
        "chat_history_trimmed": "История обрезана до {n} последних сообщений.",
        "chat_history_cleared": "История чата полностью очищена.",
        "help_text": (
            "Доступные команды:\n"
            "/help — показать список команд\n"
            "/stats — статистика текущего чата\n"
            "/trim — обрезать историю до {n} сообщений\n"
            "/clear — полностью очистить историю чата\n"
            "/git — открыть репозиторий проекта (ещё не настроено)\n"
            "/info — о проекте (из info.txt)"
        ),
        "unknown_command": "Неизвестная команда: {cmd}\nНапиши /help для списка команд.",
        "info_not_found": "Файл info.txt не найден.",
        "info_read_error": "Не удалось прочитать info.txt: {err}",
        "stats_title": "Статистика чата:",
        "stats_name": "Название: {title}",
        "stats_total": "Всего сообщений: {n}",
        "stats_user": "Сообщений пользователя: {n}",
        "stats_assistant": "Сообщений ассистента: {n}",
        "stats_created": "Создан: {dt}",
        "stats_last": "Последнее сообщение: {dt}",
        "git_not_configured": "URL репозитория пока не настраивается в GUI.",
        "palette_red_neon": "Красный неон",
        "palette_amoled": "AMOLED чёрная",
        "palette_green_matrix": "Зелёная Matrix",
        "palette_orange_navy": "Оранжево-синяя",
        "palette_jewel_blue": "Синий драгоценный",
        "palette_cyberpunk": "Киберпанк",
    },
    "en": {
        "app_title": "Vector AI",
        "chats_title": "Chats",
        "no_chat": "No chat selected",
        "btn_new_chat": "+ New chat",
        "btn_delete_chat": "Delete chat",
        "btn_settings": "Settings",
        "models_title": "Models",
        "btn_add_model": "+ Model",
        "btn_delete_model": "Delete model",
        "prompts_title": "Prompts",
        "btn_add_prompt": "+ Prompt",
        "btn_delete_prompt": "Delete prompt",
        "input_placeholder": "Type a message or command and press Enter...",
        "btn_send": "Send",
        "settings_title": "Settings",
        "settings_language": "Interface language:",
        "settings_palette": "Palette:",
        "settings_wallpaper": "Wallpaper:",
        "settings_choose_wallpaper": "Choose image...",
        "settings_clear_wallpaper": "Clear wallpaper",
        "settings_font_size": "Font size:",
        "settings_opacity": "Panel transparency (%):",
        "settings_default_model": "Default model:",
        "settings_default_prompt": "Default prompt:",
        "settings_max_history": "Max messages in history:",
        "lang_ru": "Russian",
        "lang_en": "English",
        "palette_blue_neon": "Blue neon",
        "palette_purple_neon": "Purple neon",
        "palette_teal_neon": "Teal neon",
        "palette_pink_cyan": "Pink & cyan",
        "palette_amber": "Warm neon",
        "wallpaper_none": "No wallpaper",
        "system_prefix": "System",
        "you_prefix": "You",
        "bot_prefix": "Bot",
        "rename_chat_title": "Rename chat",
        "rename_chat_label": "New title:",
        "error": "Error",
        "error_load_chat": "Failed to load chat.",
        "error_fields_required": "All fields must be filled.",
        "error_prompt_fields_required": "Short name and title must be filled.",
        "cannot_delete_default_model": "Cannot delete default model.",
        "cannot_delete_default_prompt": "Cannot delete default prompt.",
        "delete_model_title": "Delete model",
        "delete_model_question": "Delete model '{name}'?",
        "delete_prompt_title": "Delete prompt",
        "delete_prompt_question": "Delete prompt '{name}'?",
        "delete_chat_title": "Delete chat",
        "delete_chat_question": "Delete chat '{name}'?",
        "chat_cleared_question": "Clear all messages in this chat?",
        "chat_cleared_title": "Clear chat",
        "settings_updated": "Settings updated.",
        "chat_history_trimmed": "History trimmed to {n} last messages.",
        "chat_history_cleared": "Chat history cleared.",
        "help_text": (
            "Available commands:\n"
            "/help — show this help\n"
            "/stats — show chat statistics\n"
            "/trim — trim history to {n} messages\n"
            "/clear — clear chat history\n"
            "/git — open project repository (not configured yet)\n"
            "/info — about the project (from info.txt)"
        ),
        "unknown_command": "Unknown command: {cmd}\nType /help to see the list.",
        "info_not_found": "info.txt file not found.",
        "info_read_error": "Failed to read info.txt: {err}",
        "stats_title": "Chat stats:",
        "stats_name": "Title: {title}",
        "stats_total": "Total messages: {n}",
        "stats_user": "User messages: {n}",
        "stats_assistant": "Assistant messages: {n}",
        "stats_created": "Created at: {dt}",
        "stats_last": "Last message at: {dt}",
        "git_not_configured": "Repository URL is not configured in GUI yet.",
        "palette_red_neon": "Red neon",
        "palette_amoled": "AMOLED black",
        "palette_green_matrix": "Green Matrix",
        "palette_orange_navy": "Orange & navy",
        "palette_jewel_blue": "Jewel blue",
        "palette_cyberpunk": "Cyberpunk",
    },
}


def tr(config: dict, key: str) -> str:
    ui_cfg = config.get("ui", {})
    lang = ui_cfg.get("language", "ru")
    return STRINGS.get(lang, STRINGS["ru"]).get(key, STRINGS["ru"].get(key, key))


# -----------------------------
# Палитры для неонового dark UI
# -----------------------------

PALETTES = {
    "blue_neon": {
        "bg_main": "#0e1017",
        "bg_base": "#0e1017",
        "bg_panel_rgb": (23, 26, 37),
        "bg_bot_rgb": (14, 18, 40),
        "bg_user_rgb": (15, 76, 129),
        "bg_system_rgb": (40, 48, 72),
        "border_soft": "rgba(255,255,255,0.05)",
        "border_strong": "rgba(80,160,255,0.95)",
        "divider": "rgba(255,255,255,0.09)",
        "text_primary": "#F9FAFF",
        "text_secondary": "#aab3c9",
        "text_muted": "#6B7280",
        "accent": "#7584ff",
        "accent_soft": "rgba(116,129,255,0.2)",
        "accent_neon": "#a5baff",
        "danger": "#FF4F6E",
    },
    "purple_neon": {
        "bg_main": "#050413",
        "bg_base": "#050413",
        "bg_panel_rgb": (12, 8, 32),
        "bg_bot_rgb": (20, 14, 50),
        "bg_user_rgb": (90, 34, 139),
        "bg_system_rgb": (60, 34, 90),
        "border_soft": "rgba(255,255,255,0.05)",
        "border_strong": "rgba(172,98,255,0.95)",
        "divider": "rgba(255,255,255,0.08)",
        "text_primary": "#FDF4FF",
        "text_secondary": "#C4B5FD",
        "text_muted": "#6B7280",
        "accent": "#A855F7",
        "accent_soft": "rgba(168,85,247,0.25)",
        "accent_neon": "#FF00FF",
        "danger": "#FB7185",
    },
    "teal_neon": {
        "bg_main": "#021313",
        "bg_base": "#021313",
        "bg_panel_rgb": (6, 24, 24),
        "bg_bot_rgb": (4, 31, 34),
        "bg_user_rgb": (5, 94, 102),
        "bg_system_rgb": (18, 46, 50),
        "border_soft": "rgba(255,255,255,0.04)",
        "border_strong": "rgba(45,212,191,0.95)",
        "divider": "rgba(255,255,255,0.07)",
        "text_primary": "#ECFEFF",
        "text_secondary": "#A5F3FC",
        "text_muted": "#64748B",
        "accent": "#22D3EE",
        "accent_soft": "rgba(34,211,238,0.24)",
        "accent_neon": "#2DD4BF",
        "danger": "#FB7185",
    },
    "pink_cyan": {
        "bg_main": "#050312",
        "bg_base": "#050312",
        "bg_panel_rgb": (12, 10, 30),
        "bg_bot_rgb": (16, 12, 42),
        "bg_user_rgb": (116, 50, 120),
        "bg_system_rgb": (40, 26, 68),
        "border_soft": "rgba(255,255,255,0.05)",
        "border_strong": "rgba(236,72,153,0.95)",
        "divider": "rgba(255,255,255,0.08)",
        "text_primary": "#FEF2FF",
        "text_secondary": "#F9A8D4",
        "text_muted": "#6B7280",
        "accent": "#EC4899",
        "accent_soft": "rgba(236,72,153,0.27)",
        "accent_neon": "#67E8F9",
        "danger": "#FB7185",
    },
    "amber": {
        "bg_main": "#050308",
        "bg_base": "#050308",
        "bg_panel_rgb": (18, 10, 10),
        "bg_bot_rgb": (26, 16, 10),
        "bg_user_rgb": (139, 82, 20),
        "bg_system_rgb": (60, 38, 24),
        "border_soft": "rgba(255,255,255,0.04)",
        "border_strong": "rgba(251,191,36,0.95)",
        "divider": "rgba(255,255,255,0.06)",
        "text_primary": "#FFFBEB",
        "text_secondary": "#FACC15",
        "text_muted": "#78716C",
        "accent": "#FBBF24",
        "accent_soft": "rgba(251,191,36,0.24)",
        "accent_neon": "#F97316",
        "danger": "#FB7185",
    },
        "red_neon": {
        "bg_main": "#020003",
        "bg_base": "#020003",
        "bg_panel_rgb": (16, 4, 8),
        "bg_bot_rgb": (20, 6, 12),
        "bg_user_rgb": (110, 12, 24),
        "bg_system_rgb": (50, 14, 26),
        "border_soft": "rgba(255,255,255,0.05)",
        "border_strong": "rgba(255,64,64,0.95)",
        "divider": "rgba(255,255,255,0.08)",
        "text_primary": "#FFE4E6",
        "text_secondary": "#FDA4AF",
        "text_muted": "#6B7280",
        "accent": "#F97373",
        "accent_soft": "rgba(248,113,113,0.26)",
        "accent_neon": "#FF0000",
        "danger": "#FB7185",
    },
    "amoled": {
        "bg_main": "#000000",
        "bg_base": "#000000",
        "bg_panel_rgb": (6, 6, 8),
        "bg_bot_rgb": (10, 10, 14),
        "bg_user_rgb": (22, 78, 99),
        "bg_system_rgb": (24, 24, 28),
        "border_soft": "rgba(255,255,255,0.06)",
        "border_strong": "rgba(59,130,246,0.95)",
        "divider": "rgba(255,255,255,0.10)",
        "text_primary": "#F9FAFB",
        "text_secondary": "#9CA3AF",
        "text_muted": "#6B7280",
        "accent": "#3B82F6",
        "accent_soft": "rgba(59,130,246,0.23)",
        "accent_neon": "#22D3EE",
        "danger": "#F97373",
    },
    "green_matrix": {
        "bg_main": "#000000",
        "bg_base": "#000000",
        "bg_panel_rgb": (2, 10, 4),
        "bg_bot_rgb": (4, 18, 8),
        "bg_user_rgb": (8, 60, 24),
        "bg_system_rgb": (6, 32, 14),
        "border_soft": "rgba(0,255,65,0.18)",
        "border_strong": "rgba(0,255,65,0.95)",
        "divider": "rgba(0,255,65,0.24)",
        "text_primary": "#E4FFE7",
        "text_secondary": "#86EFAC",
        "text_muted": "#6B7280",
        "accent": "#22C55E",
        "accent_soft": "rgba(34,197,94,0.24)",
        "accent_neon": "#00FF41",
        "danger": "#FB7185",
    },
    "orange_navy": {
        "bg_main": "#020617",
        "bg_base": "#020617",
        "bg_panel_rgb": (10, 12, 36),
        "bg_bot_rgb": (12, 16, 46),
        "bg_user_rgb": (148, 51, 13),
        "bg_system_rgb": (30, 28, 60),
        "border_soft": "rgba(255,255,255,0.05)",
        "border_strong": "rgba(249,115,22,0.95)",
        "divider": "rgba(255,255,255,0.07)",
        "text_primary": "#F9FAFB",
        "text_secondary": "#FED7AA",
        "text_muted": "#6B7280",
        "accent": "#F97316",
        "accent_soft": "rgba(249,115,22,0.25)",
        "accent_neon": "#FF6B00",
        "danger": "#FB7185",
    },
    "jewel_blue": {
        "bg_main": "#020617",
        "bg_base": "#020617",
        "bg_panel_rgb": (8, 16, 36),
        "bg_bot_rgb": (10, 20, 52),
        "bg_user_rgb": (37, 99, 235),
        "bg_system_rgb": (22, 30, 64),
        "border_soft": "rgba(148,163,184,0.35)",
        "border_strong": "rgba(59,130,246,0.95)",
        "divider": "rgba(148,163,184,0.40)",
        "text_primary": "#EFF6FF",
        "text_secondary": "#BFDBFE",
        "text_muted": "#64748B",
        "accent": "#3B82F6",
        "accent_soft": "rgba(59,130,246,0.26)",
        "accent_neon": "#60A5FA",
        "danger": "#FB7185",
    },
    "cyberpunk": {
        "bg_main": "#050012",
        "bg_base": "#050012",
        "bg_panel_rgb": (18, 6, 40),
        "bg_bot_rgb": (22, 10, 52),
        "bg_user_rgb": (190, 24, 93),
        "bg_system_rgb": (56, 16, 96),
        "border_soft": "rgba(244,114,182,0.28)",
        "border_strong": "rgba(244,114,182,0.95)",
        "divider": "rgba(59,130,246,0.40)",
        "text_primary": "#FDF2FF",
        "text_secondary": "#F9A8D4",
        "text_muted": "#A5B4FC",
        "accent": "#E11D48",
        "accent_soft": "rgba(225,29,72,0.24)",
        "accent_neon": "#FF00FF",
        "danger": "#FB7185",
    },
}

DEFAULT_PALETTE_KEY = "blue_neon"


class Composer(QPlainTextEdit):
    sendRequested = Signal()
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not (event.modifiers() & (Qt.ShiftModifier | Qt.ControlModifier | Qt.AltModifier)):
            self.sendRequested.emit()
            return
        super().keyPressEvent(event)
    def text(self):
        return self.toPlainText()

class StreamWorker(QObject):
    review_requested = Signal(str, str, object)
    directory = None

    def approve(self, path, diff):
        reply = {'ready': threading.Event(), 'accepted': False}
        self.review_requested.emit(path, diff, reply)
        while not reply['ready'].wait(.1):
            if self.stop.is_set(): return False
        return reply['accepted']

    chunk = Signal(str, str)
    finished = Signal(str, bool)
    def __init__(self, config, info, messages, think_mode=None):
        super().__init__()
        self.config, self.info, self.messages, self.think_mode = config, info, messages, think_mode
        self.stop = threading.Event()
    def run(self):
        error = ''
        try:
            stream = run_project(self) if self.directory else stream_model(self.config, self.info, self.messages, self.stop, self.think_mode)
            for kind, chunk in stream:
                self.chunk.emit(kind, chunk)
        except Exception as e:
            if not self.stop.is_set(): error = str(e)
        self.finished.emit(error, self.stop.is_set())

class CapabilityDispatcher(QObject):
    ready = Signal(str, object)


def detect_thinking_capability(provider, model_id, url):
    """Return (supported, mandatory) or None when capability cannot be determined."""
    import urllib.request
    if provider == 'ollama':
        req = urllib.request.Request(url.rstrip('/') + '/api/show', data=json.dumps({'model': model_id}).encode(), headers={'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(req, timeout=6) as response: data = json.load(response)
        metadata = data.get('thinking')
        if isinstance(metadata, dict) and isinstance(metadata.get('values'), list):
            values = metadata['values']
            if values == [False]: return (False, False)
            if values == [True] or (values and all(isinstance(v, str) for v in values)): return (True, True)
            if True in values: return (True, False)
        caps = data.get('capabilities')
        if isinstance(caps, list): return ('thinking' in caps, False)
        return None
    with urllib.request.urlopen('https://openrouter.ai/api/v1/models', timeout=8) as response:
        catalog = json.load(response)
    for model in catalog.get('data', []):
        if model.get('id') == model_id:
            meta = model.get('reasoning')
            if isinstance(meta, dict): return (True, bool(meta.get('mandatory')))
            return (False, False)
    return None

class OllamaWorker(QObject):
    finished = Signal(object, str)
    def __init__(self, url):
        super().__init__(); self.url = url
    def run(self):
        try: self.finished.emit(ollama_list(self.url), '')
        except Exception as e: self.finished.emit([], str(e))

class PanelZoom(QObject):
    def __init__(self, window):
        super().__init__(window); self.window = window
        QApplication.instance().installEventFilter(self)
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Show and isinstance(obj, QDialog):
            size = self.window.config.get('ui', {}).get('panel_font_sizes', {}).get('dialogs')
            if size:
                font = QFont(obj.font()); font.setPointSize(int(size)); obj.setFont(font)
            return False
        if event.type() != QEvent.Wheel or not (event.modifiers() & Qt.ControlModifier): return False
        if not isinstance(obj, QWidget): return False
        w = obj
        group = None
        while w:
            if isinstance(w, QDialog): group = 'dialogs'; break
            if w is self.window.left_panel: group = 'left'; break
            if w is self.window.center_panel: group = 'center'; break
            if w is self.window.right_panel: group = 'right'; break
            w = w.parentWidget()
        if not group: return False
        delta = event.angleDelta().y()
        if not delta: return True
        cfg = self.window.config.setdefault('ui', {}).setdefault('panel_font_sizes', {})
        value = max(7, min(28, int(cfg.get(group, self.window.config.get('ui', {}).get('font_size', 11))) + (1 if delta > 0 else -1)))
        cfg[group] = value
        if group == 'dialogs':
            dialog = obj
            while dialog and not isinstance(dialog, QDialog): dialog = dialog.parentWidget()
            target = dialog
        else: target = {'left': self.window.left_panel, 'center': self.window.center_panel, 'right': self.window.right_panel}[group]
        if target:
            font = QFont(target.font()); font.setPointSize(value); target.setFont(font)
        if group == 'center': self.window.refresh_history()
        save_config(self.window.config)
        return True

class ModelWorker(QObject):
    finished = Signal(str, str)   # answer, error

    def __init__(self, client, modeldata, messages):
        super().__init__()
        self._client = client
        self._modeldata = modeldata
        self._messages = messages

    def run(self):
        try:
            answer = ask_model(self._client, self._modeldata, self._messages)
            self.finished.emit(answer, "")
        except Exception as e:
            self.finished.emit("", str(e))


class CredentialDialog(ThemedDialog):
    def __init__(self, parent):
        super().__init__(parent, 'OpenRouter API key', icon_name='lock', width=510)
        ru = parent.config.get('ui', {}).get('language', 'ru') == 'ru'
        self.key_input = QLineEdit()
        self.key_input.setEchoMode(QLineEdit.Password)
        self.body_layout.addWidget(self.key_input)
        self.add_button('Удалить ключ' if ru else 'Remove key', 'danger', self.remove_key, left=True)
        self.add_button('Отмена' if ru else 'Cancel', 'secondary', self.reject)
        self.add_button('Сохранить' if ru else 'Save', 'primary', self.save_key, default=True)
        self.ru = ru

    def save_key(self):
        try:
            set_openrouter_key(self.key_input.text())
        except Exception:
            QMessageBox.warning(self, 'OpenRouter', 'Не удалось сохранить ключ в хранилище системы. Проверьте системное хранилище учётных данных.' if self.ru else 'Could not save the key in the system credential store.')
            return
        self.key_input.clear()
        self.accept()

    def remove_key(self):
        try:
            clear_openrouter_key()
        except Exception:
            QMessageBox.warning(self, 'OpenRouter', 'Не удалось удалить ключ из системного хранилища.' if self.ru else 'Could not remove the key from the system credential store.')
            return
        self.key_input.clear()
        self.accept()

class SettingsDialog(ThemedDialog):
    def __init__(self, parent: "ChatWindow"):
        super().__init__(parent, tr(parent.config, "settings_title"), icon_name="settings", width=700)
        self.parent_window = parent
        self.config = parent.config
        layout = self.body_layout
        form = QFormLayout()
        form.setVerticalSpacing(12)

        ui_cfg = self.config.get("ui", {})

        # язык
        self.lang_combo = QComboBox()
        self.lang_combo.addItem(tr(self.config, "lang_ru"), "ru")
        self.lang_combo.addItem(tr(self.config, "lang_en"), "en")
        current_lang = ui_cfg.get("language", "ru")
        for i in range(self.lang_combo.count()):
            if self.lang_combo.itemData(i) == current_lang:
                self.lang_combo.setCurrentIndex(i)
                break
        form.addRow(tr(self.config, "settings_language"), self.lang_combo)

        # палитра
        self.palette_combo = QComboBox()
        self.palette_combo.addItem(tr(self.config, "palette_blue_neon"), "blue_neon")
        self.palette_combo.addItem(tr(self.config, "palette_purple_neon"), "purple_neon")
        self.palette_combo.addItem(tr(self.config, "palette_teal_neon"), "teal_neon")
        self.palette_combo.addItem(tr(self.config, "palette_pink_cyan"), "pink_cyan")
        self.palette_combo.addItem(tr(self.config, "palette_amber"), "amber")
        self.palette_combo.addItem(tr(self.config, "palette_red_neon"), "red_neon")
        self.palette_combo.addItem(tr(self.config, "palette_amoled"), "amoled")
        self.palette_combo.addItem(tr(self.config, "palette_green_matrix"), "green_matrix")
        self.palette_combo.addItem(tr(self.config, "palette_orange_navy"), "orange_navy")
        self.palette_combo.addItem(tr(self.config, "palette_jewel_blue"), "jewel_blue")
        self.palette_combo.addItem(tr(self.config, "palette_cyberpunk"), "cyberpunk")
        current_palette = ui_cfg.get("palette", DEFAULT_PALETTE_KEY)
        for i in range(self.palette_combo.count()):
            if self.palette_combo.itemData(i) == current_palette:
                self.palette_combo.setCurrentIndex(i)
                break
        form.addRow(tr(self.config, "settings_palette"), self.palette_combo)

        # обои
        self.wallpaper_path_label = QLabel()
        wallpaper = ui_cfg.get("wallpaper", "none")
        if wallpaper == "none" or not wallpaper:
            self.wallpaper_path_label.setText(tr(self.config, "wallpaper_none"))
        else:
            self.wallpaper_path_label.setText(wallpaper)

        wallpaper_buttons_layout = QHBoxLayout()
        self.choose_wallpaper_btn = QPushButton("Выбрать" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Choose")
        self.clear_wallpaper_btn = QPushButton("Убрать" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Clear")
        wallpaper_buttons_layout.addWidget(self.choose_wallpaper_btn)
        wallpaper_buttons_layout.addWidget(self.clear_wallpaper_btn)

        wallpaper_layout = QVBoxLayout()
        wallpaper_layout.addWidget(self.wallpaper_path_label)
        wallpaper_layout.addLayout(wallpaper_buttons_layout)
        form.addRow(tr(self.config, "settings_wallpaper"), wallpaper_layout)

        self.choose_wallpaper_btn.clicked.connect(self.choose_wallpaper)
        self.clear_wallpaper_btn.clicked.connect(self.clear_wallpaper)

        # шрифт
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 32)
        self.font_size_spin.setValue(ui_cfg.get("font_size", 11))
        form.addRow(tr(self.config, "settings_font_size"), self.font_size_spin)

        # прозрачность
        self.opacity_spin = QSpinBox()
        self.opacity_spin.setRange(20, 100)
        self.opacity_spin.setValue(ui_cfg.get("opacity", 92))
        form.addRow(tr(self.config, "settings_opacity"), self.opacity_spin)

        # дефолтная модель
        self.default_model_combo = QComboBox()
        models_cfg = self.config.get("models", {})
        for key, info in models_cfg.items():
            label = info.get("label", key) if isinstance(info, dict) else str(info)
            self.default_model_combo.addItem(label, userData=key)
        current_default_model = self.config.get("default_model")
        if current_default_model:
            for i in range(self.default_model_combo.count()):
                if self.default_model_combo.itemData(i) == current_default_model:
                    self.default_model_combo.setCurrentIndex(i)
                    break
        form.addRow(tr(self.config, "settings_default_model"), self.default_model_combo)

        # дефолтный промпт
        self.default_prompt_combo = QComboBox()
        prompts_cfg = self.config.get("prompts", {})
        for key, info in prompts_cfg.items():
            label = info.get("label", key) if isinstance(info, dict) else str(info)
            self.default_prompt_combo.addItem(label, userData=key)
        current_default_prompt = self.config.get("default_prompt")
        if current_default_prompt:
            for i in range(self.default_prompt_combo.count()):
                if self.default_prompt_combo.itemData(i) == current_default_prompt:
                    self.default_prompt_combo.setCurrentIndex(i)
                    break
        form.addRow(tr(self.config, "settings_default_prompt"), self.default_prompt_combo)

        # max history
        self.max_history_spin = QSpinBox()
        self.max_history_spin.setRange(1, 500)
        self.max_history_spin.setValue(self.config.get("max_history_messages", 20))
        form.addRow(tr(self.config, "settings_max_history"), self.max_history_spin)

        layout.addLayout(form)
        self.key_button = QPushButton('OpenRouter API key')
        self.key_button.clicked.connect(self.open_credentials)
        layout.addWidget(self.key_button)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        if self.config.get("ui", {}).get("language", "ru") == "ru":
            buttons.button(QDialogButtonBox.Ok).setText("Сохранить")
            buttons.button(QDialogButtonBox.Cancel).setText("Отмена")
        self.footer_layout.addWidget(buttons)
        self.footer.show()

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        self._wallpaper_value = wallpaper

    def open_credentials(self):
        CredentialDialog(self).exec()

    def choose_wallpaper(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            tr(self.config, "settings_choose_wallpaper"),
            str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)",
        )
        if file_path:
            self._wallpaper_value = file_path
            self.wallpaper_path_label.setText(file_path)

    def clear_wallpaper(self):
        self._wallpaper_value = "none"
        self.wallpaper_path_label.setText(tr(self.config, "wallpaper_none"))

    def accept(self):
        ui_cfg = self.config.get("ui", {})

        ui_cfg["language"] = self.lang_combo.currentData()
        ui_cfg["palette"] = self.palette_combo.currentData()
        ui_cfg["wallpaper"] = self._wallpaper_value
        ui_cfg["font_size"] = int(self.font_size_spin.value())
        ui_cfg["opacity"] = int(self.opacity_spin.value())

        palette_key = ui_cfg.get("palette", DEFAULT_PALETTE_KEY)
        ui_cfg["colors"] = PALETTES.get(palette_key, PALETTES[DEFAULT_PALETTE_KEY]).copy()

        self.config["ui"] = ui_cfg

        model_key = self.default_model_combo.currentData()
        if model_key:
            self.config["default_model"] = model_key

        prompt_key = self.default_prompt_combo.currentData()
        if prompt_key:
            self.config["default_prompt"] = prompt_key

        self.config["max_history_messages"] = int(self.max_history_spin.value())

        save_config(self.config)

        self.parent_window.max_history = self.config.get("max_history_messages", 20)

        self.parent_window.apply_font_settings()
        self.parent_window.apply_theme()
        self.parent_window.update_translations()
        self.parent_window.refresh_history()

        super().accept()


class ChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.config = init_project()
        ui_cfg = self.config.setdefault("ui", {})
        ui_cfg.setdefault("language", "ru")
        ui_cfg.setdefault("font_size", 11)
        ui_cfg.setdefault("wallpaper", "none")
        ui_cfg.setdefault("palette", DEFAULT_PALETTE_KEY)
        ui_cfg.setdefault("opacity", 92)
        if "colors" not in ui_cfg:
            ui_cfg["colors"] = PALETTES[DEFAULT_PALETTE_KEY].copy()
        save_config(self.config)

        self.client = None
        self._active_thread = None
        self._ollama_thread = None
        self._expanded_thinking = set()
        self._capabilities = {}
        self._cap_pending = set()
        self._cap_dispatcher = CapabilityDispatcher(self)
        self._cap_dispatcher.ready.connect(self.capability_ready)
        self.max_history = self.config.get("max_history_messages", 20)

        self.current_chat_file: Path | None = None
        self.current_chat_data: dict | None = None

        self.current_model_key: str = self.config.get("default_model", "gpt4mini")
        self.current_prompt_key: str = self.config.get("default_prompt", "default")

        # frameless окно + custom title bar
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self._drag_pos: QPoint | None = None
        self._is_maximized = False

        self.projects = {}
        self.noca_panel = None
        self.apply_font_settings()
        self._build_ui()
        self.apply_theme()
        self.update_translations()

        self.load_chats_list()
        self.auto_open_first_chat()
        if not self.current_chat_file: self.create_new_chat()
        self.zoom_filter = PanelZoom(self)
        for name, panel in (("left", self.left_panel), ("center", self.center_panel), ("right", self.right_panel)):
            size = self.config.get("ui", {}).get("panel_font_sizes", {}).get(name)
            if size:
                font = QFont(panel.font()); font.setPointSize(int(size)); panel.setFont(font)
        self.ollama_refresh_timer = QTimer(self)
        self.ollama_refresh_timer.setInterval(30000)
        self.ollama_refresh_timer.timeout.connect(self.auto_discover_ollama)
        self.ollama_refresh_timer.start()
        QTimer.singleShot(1200, self.auto_discover_ollama)

    # -----------------------------
    # Шрифт и тема
    # -----------------------------

    def apply_font_settings(self):
        ui_cfg = self.config.get("ui", {})
        font_size = ui_cfg.get("font_size", 11)

        app = QApplication.instance()
        if app is None:
            return

        app_font = app.font()
        app_font.setPointSize(font_size)
        app.setFont(app_font)

    def build_stylesheet(self) -> str:
        ui_cfg = self.config.get("ui", {})
        palette_key = ui_cfg.get("palette", DEFAULT_PALETTE_KEY)

        # всегда берём палитру из PALETTES, а старые ui["colors"] игнорируем
        c = PALETTES.get(palette_key, PALETTES[DEFAULT_PALETTE_KEY])

        opacity = ui_cfg.get("opacity", 92) / 100.0
        panel_alpha = f"{opacity:.2f}"
        bot_alpha = f"{min(opacity + 0.03, 1.0):.2f}"
        user_alpha = f"{min(opacity + 0.05, 1.0):.2f}"
        system_alpha = f"{max(opacity - 0.30, 0.15):.2f}"

        bg_panel = f"rgba({c['bg_panel_rgb'][0]},{c['bg_panel_rgb'][1]},{c['bg_panel_rgb'][2]},{panel_alpha})"
        bg_bot = f"rgba({c['bg_bot_rgb'][0]},{c['bg_bot_rgb'][1]},{c['bg_bot_rgb'][2]},{bot_alpha})"
        bg_user = f"rgba({c['bg_user_rgb'][0]},{c['bg_user_rgb'][1]},{c['bg_user_rgb'][2]},{user_alpha})"
        bg_system = f"rgba({c['bg_system_rgb'][0]},{c['bg_system_rgb'][1]},{c['bg_system_rgb'][2]},{system_alpha})"

        wallpaper = ui_cfg.get("wallpaper", "none")
        if wallpaper and wallpaper != "none" and Path(wallpaper).exists():
            wallpaper = str(Path(wallpaper).resolve()).replace("\\", "/")
            bg_root = f"""
            QWidget#Root {{
                background-image: url("{wallpaper}");
                background-position: center;
                background-repeat: no-repeat;
            }}
            """
        else:
            bg_root = f"""
            QWidget#Root {{
                background: {c['bg_base']};
            }}
            """

        qss = f"""
        QMainWindow {{
            background-color: {c['bg_main']};
        }}

        {bg_root}

        QWidget#TitleBar {{
            background-color: {bg_panel};
            border-radius: 10px;
            border: 1px solid {c['border_soft']};
        }}
        QLabel#TitleLabel {{
            color: {c['text_secondary']};
        }}
        QPushButton#TitleButton {{
            background-color: transparent;
            border: none;
            color: {c['text_secondary']};
            padding: 2px 8px;
            border-radius: 6px;
        }}
        QPushButton#TitleButton:hover {{
            background-color: {c['accent_soft']};
            color: {c['text_primary']};
        }}
        QPushButton#TitleButtonClose {{
            background-color: transparent;
            border: none;
            color: {c['danger']};
            padding: 2px 8px;
            border-radius: 6px;
        }}
        QPushButton#TitleButtonClose:hover {{
            background-color: rgba(239,68,68,0.18);
            color: #FEE2E2;
        }}

        QWidget#LeftPanel, QWidget#CenterPanel, QWidget#RightPanel {{
            background-color: {bg_panel};
            border-radius: 16px;
            border: 1px solid {c['border_soft']};
        }}

        QLabel#ChatsTitle, QLabel#ChatTitleLabel, QLabel#ModelsLabel, QLabel#PromptsLabel {{
            color: {c['text_secondary']};
        }}

        QListWidget {{
            background-color: transparent;
            border: 1px solid {c['border_soft']};
            border-radius: 12px;
            padding: 4px;
            color: {c['text_primary']};
        }}
        QListWidget::item {{
            padding: 5px 8px;
            border-radius: 8px;
        }}
        QListWidget::item:selected {{
            background-color: {c['accent_soft']};
            border: 1px solid {c['accent']};
        }}
        QListWidget::item:hover:!selected {{
            background-color: rgba(255,255,255,0.04);
        }}

        QPushButton {{
            background-color: rgba(255,255,255,0.02);
            border-radius: 10px;
            border: 1px solid {c['border_soft']};
            padding: 4px 10px;
            color: {c['text_secondary']};
        }}
        QPushButton:hover {{
            border-color: {c['accent']};
            background-color: {c['accent_soft']};
            color: {c['text_primary']};
        }}
        QPushButton:pressed {{
            border-color: {c['accent_neon']};
            background-color: rgba(0,224,255,0.12);
        }}

        QTextEdit {{
            background-color: transparent;
            border-radius: 0px;
            border: none;
            padding: 0px;
            color: {c['text_primary']};
            font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont;
        }}
        QPlainTextEdit, QLineEdit {{
            background-color: rgba(5,7,18,0.9);
            border-radius: 10px;
            border: 1px solid {c['border_soft']};
            padding: 4px 8px;
            color: {c['text_primary']};
        }}
        QPlainTextEdit:focus, QLineEdit:focus {{
            border-color: {c['accent']};
        }}

        QSplitter::handle {{
            background-color: {c['divider']};
        }}
        QSplitter::handle:hover {{
            background-color: {c['accent']};
        }}

        QDialog {{
            background-color: {bg_panel};
            border-radius: 14px;
            border: 1px solid {c['border_soft']};
        }}
        QDialog QLabel {{
            color: {c['text_secondary']};
        }}

        QMessageBox {{
            background-color: {bg_panel};
            border-radius: 14px;
        }}

        QSpinBox, QComboBox {{
            background-color: rgba(5,7,18,0.9);
            border-radius: 8px;
            border: 1px solid {c['border_soft']};
            padding: 2px 6px;
            color: {c['text_primary']};
        }}
        """
        # сохраняем, чтобы reuse в refresh_history
        self._bg_bot = bg_bot
        self._bg_user = bg_user
        self._bg_system = bg_system
        self._colors_cache = c
        return qss

    def apply_theme(self):
        app = QApplication.instance()
        if app is None:
            return
        palette_key = self.config.get("ui", {}).get("palette", DEFAULT_PALETTE_KEY)
        palette = PALETTES.get(palette_key, PALETTES[DEFAULT_PALETTE_KEY])
        extra = "QPushButton#ReasoningToggle:checked { background: %s; border-color: %s; color: %s; }" % (palette['accent_soft'], palette['accent'], palette['text_primary'])
        app.setStyleSheet(self.build_stylesheet() + reference_stylesheet(palette, self.config.get("ui", {}).get("opacity", 92)) + extra)
        from vector_style.design_system import tokens
        t = tokens()
        for button, name in [(self.agent_button,'code'),(self.chat_button,'chat'),(self.folder_button,'folder'),(self.noca_button,'screen'),(self.attach_button,'image'),(self.think_mode,'spark'),(self.stop_button,'stop'),(self.send_button,'send'),(self.delete_chat_button,'trash'),(self.delete_prompt_button,'trash'),(self.delete_model_button,'trash')]:
            button.setIcon(glyph(name, t['on_accent'] if button is self.send_button else t['muted']))
            button.setIconSize(QSize(18,18))
        self.settings_button.setIcon(vector_icon('settings',t['muted']))
        self.new_chat_button.setIcon(vector_icon('plus',t['accent']))
        self.right_tabs.setTabIcon(0,glyph('layers',t['accent']))
        self.right_tabs.setTabIcon(1,glyph('pen',t['accent']))
        self.welcome.title.setStyleSheet('font-size:28px;font-weight:700;color:'+t['text'])
        self.welcome.hint.setStyleSheet('font-size:14px;color:'+t['muted'])

    # -----------------------------
    # Перевод интерфейса
    # -----------------------------

    def update_translations(self):
        self.title_label.setText(tr(self.config, "app_title"))
        if self.current_chat_data is None:
            self.chat_title_label.setText(tr(self.config, "no_chat"))
        else:
            title = self.current_chat_data.get("title", "")
            self.chat_title_label.setText(title)

        self.chats_title.setText(tr(self.config, "chats_title"))
        self.new_chat_button.setText("+ Чат" if self.config.get("ui", {}).get("language", "ru") == "ru" else "+ Chat")
        self.delete_chat_button.setText("Удалить" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Delete")
        self.settings_button.setText("Настройки" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Settings")

        self.right_tabs.setTabText(0, tr(self.config, "models_title"))
        self.right_tabs.setTabText(1, tr(self.config, "prompts_title"))
        self.models_label.setText(tr(self.config, "models_title"))
        self.add_model_button.setText("+ "+ ("Добавить" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Add"))
        self.delete_model_button.setText("Удалить" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Delete")

        self.prompts_label.setText(tr(self.config, "prompts_title"))
        self.add_prompt_button.setText("+ "+ ("Добавить" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Add"))
        self.delete_prompt_button.setText("Удалить" if self.config.get("ui", {}).get("language", "ru") == "ru" else "Delete")

        self.input_field.setPlaceholderText("" )
        self.send_button.setText(tr(self.config, "btn_send"))
        ru = self.config.get("ui", {}).get("language", "ru") == "ru"
        self.attach_button.setText("Изображение" if ru else "Image")
        self.stop_button.setText("Стоп" if ru else "Stop")
        self.think_mode.setText("Мышление" if ru else "Thinking")
        self.new_chat_button.setText('Новый чат' if ru else 'New chat')
        self.chat_button.setText('Чат' if ru else 'Chat'); self.agent_button.setText('Агент' if ru else 'Agent')
        self.mode(self.agent_button.isChecked(), prompt=False)

    # -----------------------------
    # UI + кастомный TitleBar
    # -----------------------------

    def _build_ui(self):
        central = QWidget(objectName="Root")
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(8)

        # Title bar
        self.title_bar = QWidget(objectName="TitleBar")
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(10, 4, 10, 4)
        title_layout.setSpacing(6)

        self.title_label = QLabel(tr(self.config, "app_title"), objectName="TitleLabel")

        brand = QLabel(); brand.setPixmap(mark(26)); title_layout.addWidget(brand)
        title_layout.addWidget(self.title_label)
        title_layout.addStretch(1)

        self.btn_min = QPushButton("–")
        self.btn_min.setObjectName("TitleButton")
        self.btn_max = QPushButton("□")
        self.btn_max.setObjectName("TitleButton")
        self.btn_close = QPushButton("×")
        self.btn_close.setObjectName("TitleButtonClose")

        self.btn_min.clicked.connect(self.showMinimized)
        self.btn_max.clicked.connect(self.toggle_max_restore)
        self.btn_close.clicked.connect(self.close)

        title_layout.addWidget(self.btn_min)
        title_layout.addWidget(self.btn_max)
        title_layout.addWidget(self.btn_close)

        root_layout.addWidget(self.title_bar, 0)

        # Основное содержимое
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(8)

        # ЛЕВАЯ ПАНЕЛЬ
        left_panel = self.left_panel = QWidget(objectName="LeftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(10, 10, 10, 10)
        left_layout.setSpacing(8)

        self.chats_title = QLabel(tr(self.config, "chats_title"), objectName="ChatsTitle")
        left_layout.addWidget(self.chats_title)

        self.chat_list = QListWidget()
        self.chat_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.chat_list.setSortingEnabled(False)
        self.chat_list.itemClicked.connect(self.on_chat_selected)
        self.chat_list.itemDoubleClicked.connect(self.on_chat_rename_requested)
        left_layout.addWidget(self.chat_list, stretch=1)

        buttons_layout = QVBoxLayout()
        self.new_chat_button = QPushButton(tr(self.config, "btn_new_chat"))
        self.new_chat_button.clicked.connect(self.create_new_chat)

        self.delete_chat_button = QPushButton(tr(self.config, "btn_delete_chat"))
        self.delete_chat_button.clicked.connect(self.delete_selected_chat)

        self.settings_button = QPushButton(tr(self.config, "⚙"))
        self.settings_button.clicked.connect(self.open_settings)

        left_layout.insertWidget(1,self.new_chat_button)
        self.new_chat_button.setObjectName("NewChat")
        buttons_layout.addWidget(self.delete_chat_button)
        buttons_layout.addWidget(self.settings_button)
        left_layout.addLayout(buttons_layout)

        # ЦЕНТР
        center_panel = self.center_panel = QWidget(objectName="CenterPanel")
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(10, 10, 10, 10)
        center_layout.setSpacing(8)

        # Заголовок чата
        self.chat_title_label = QLabel(tr(self.config, "no_chat"), objectName="ChatTitleLabel")
        head = QHBoxLayout()
        head.addWidget(self.chat_title_label, 1)
        self.noca_button = QPushButton('NOCA'); self.noca_button.clicked.connect(self.open_noca)
        self.noca_button.setToolTip('NVIDIA Open Computer Agent')
        head.addWidget(self.noca_button); center_layout.addLayout(head)

        # История
        self.history = QTextBrowser()
        self.history.setOpenLinks(False)
        self.history.anchorClicked.connect(self.history_link_clicked)
        self.history.setObjectName("ChatHistory")
        self.history.setReadOnly(True)
        center_layout.addWidget(self.history, stretch=1)
        self.wait_label = QLabel("")
        self.wait_label.setAlignment(Qt.AlignCenter)
        self.wait_label.hide()
        center_layout.addWidget(self.wait_label)
        self.wait_timer = QTimer(self)
        self.wait_timer.setInterval(1000)
        self.wait_timer.timeout.connect(self.update_wait_status)

        # Поле ввода и действия расположены отдельно от истории.
        self.input_field = Composer()
        self.input_field.setObjectName("Composer")
        self.input_field.setMinimumHeight(88)
        self.input_field.setMaximumHeight(120)
        self.input_field.setTabChangesFocus(True)
        self.input_field.setPlaceholderText("" )
        self.input_field.sendRequested.connect(self.send_message)
        options = QHBoxLayout()
        self.chat_button = QPushButton(); self.agent_button = QPushButton()
        for b in (self.chat_button, self.agent_button):
            b.setObjectName('Mode'); b.setCheckable(True); options.addWidget(b)
        self.chat_button.clicked.connect(lambda: self.mode(False))
        self.agent_button.clicked.connect(lambda: self.mode(True))
        self.folder_button = QPushButton(); self.folder_button.clicked.connect(self.pick_project)
        options.addWidget(self.folder_button); options.addStretch(1)
        center_layout.addLayout(options)
        center_layout.addWidget(self.input_field)
        input_layout = QHBoxLayout()
        self.attach_button = QPushButton("Изображение")
        self.attach_button.clicked.connect(self.send_image)
        self.send_button = QPushButton(tr(self.config, "btn_send"))
        self.send_button.setObjectName("WorkspacePrimary")
        self.send_button.clicked.connect(self.send_message)
        self.stop_button = QPushButton("Стоп")
        self.stop_button.clicked.connect(self.stop_generation)
        self.stop_button.setEnabled(False)
        input_layout.addWidget(self.attach_button)
        self.think_mode = QPushButton("Мышление")
        self.think_mode.setObjectName("ReasoningToggle")
        self.think_mode.setCheckable(True)
        self.think_mode.toggled.connect(self.thinking_mode_changed)
        input_layout.addWidget(self.think_mode)
        input_layout.addStretch(1)
        input_layout.addWidget(self.stop_button)
        input_layout.addWidget(self.send_button)
        center_layout.addLayout(input_layout)
        self.welcome = Welcome(self)
        self.history.viewport().installEventFilter(self)

        # ПРАВАЯ ПАНЕЛЬ
        right_panel = self.right_panel = QWidget(objectName="RightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.setSpacing(8)

        self.right_tabs = QTabWidget()
        models_page = QWidget()
        prompts_page = QWidget()
        model_layout = QVBoxLayout(models_page)
        prompt_layout = QVBoxLayout(prompts_page)
        model_layout.setContentsMargins(4, 4, 4, 4)
        prompt_layout.setContentsMargins(4, 4, 4, 4)
        self.right_tabs.addTab(models_page, tr(self.config, "models_title"))
        self.right_tabs.addTab(prompts_page, tr(self.config, "prompts_title"))
        right_layout.addWidget(self.right_tabs)
        models_header_layout = QHBoxLayout()
        self.models_label = QLabel(tr(self.config, "models_title"), objectName="ModelsLabel")
        self.add_model_button = QPushButton(tr(self.config, "btn_add_model"))
        models_header_layout.addWidget(self.models_label)
        models_header_layout.addStretch(1)
        models_header_layout.addWidget(self.add_model_button)
        model_layout.addLayout(models_header_layout)

        self.model_provider_tabs = QTabBar()
        self.model_provider_tabs.addTab("API")
        self.model_provider_tabs.addTab("Ollama")
        self.model_provider_tabs.currentChanged.connect(self.filter_models)
        model_layout.addWidget(self.model_provider_tabs)
        self.models_list = QListWidget()
        self.models_list.itemClicked.connect(self.on_model_selected)
        self.models_list.itemDoubleClicked.connect(self.on_model_edit_requested)
        model_layout.addWidget(self.models_list, stretch=1)

        models_buttons_layout = QHBoxLayout()
        self.delete_model_button = QPushButton(tr(self.config, "btn_delete_model"))
        models_buttons_layout.addStretch(1)
        models_buttons_layout.addWidget(self.delete_model_button)
        self.ollama_button = QPushButton("Ollama")
        self.ollama_button.clicked.connect(self.add_ollama_models)
        models_buttons_layout.insertWidget(0, self.ollama_button)
        model_layout.addLayout(models_buttons_layout)

        prompts_header_layout = QHBoxLayout()
        self.prompts_label = QLabel(tr(self.config, "prompts_title"), objectName="PromptsLabel")
        self.add_prompt_button = QPushButton(tr(self.config, "btn_add_prompt"))
        prompts_header_layout.addWidget(self.prompts_label)
        prompts_header_layout.addStretch(1)
        prompts_header_layout.addWidget(self.add_prompt_button)
        prompt_layout.addLayout(prompts_header_layout)

        self.prompts_list = QListWidget()
        self.prompts_list.itemClicked.connect(self.on_prompt_selected)
        self.prompts_list.itemDoubleClicked.connect(self.on_prompt_edit_requested)
        prompt_layout.addWidget(self.prompts_list, stretch=1)

        prompts_buttons_layout = QHBoxLayout()
        self.delete_prompt_button = QPushButton(tr(self.config, "btn_delete_prompt"))
        prompts_buttons_layout.addStretch(1)
        prompts_buttons_layout.addWidget(self.delete_prompt_button)
        prompt_layout.addLayout(prompts_buttons_layout)

        main_splitter = DividerSplitter(Qt.Horizontal)
        main_splitter.addWidget(left_panel)
        main_splitter.addWidget(center_panel)
        main_splitter.addWidget(right_panel)

        main_splitter.setStretchFactor(0, 0)
        main_splitter.setStretchFactor(1, 1)
        main_splitter.setStretchFactor(2, 0)

        content_layout.addWidget(main_splitter)
        root_layout.addWidget(content, 1)

        self.setCentralWidget(central)
        self.resize(1320, 820)

        self.load_models_and_prompts()

        self.add_model_button.clicked.connect(self.add_model_dialog)
        self.add_prompt_button.clicked.connect(self.add_prompt_dialog)
        self.delete_model_button.clicked.connect(self.delete_selected_model)
        self.delete_prompt_button.clicked.connect(self.delete_selected_prompt)

    # -----------------------------
    # TitleBar drag / maximize
    # -----------------------------

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.title_bar.underMouse():
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def toggle_max_restore(self):
        if self._is_maximized:
            self.showNormal()
        else:
            self.showMaximized()
        self._is_maximized = not self._is_maximized

    # -----------------------------
    # Настройки, системные сообщения
    # -----------------------------

    def open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec():
            self.load_models_and_prompts()
            self.print_system_message(tr(self.config, "settings_updated"), save=True)

    def print_system_message(self, text: str, save: bool = False):
        if save and self.current_chat_data and self.current_chat_file:
            add_message(self.current_chat_data, "system", text)
            save_chat(self.current_chat_file, self.current_chat_data)
            self.refresh_history()
            return

        if not self.current_chat_data:
            html = self.history.toHtml()
            app_text = (
                "<div style='margin:6px 0;padding:6px 8px;border-radius:10px;"
                "border:1px solid rgba(255,255,255,0.04);"
                "background-color: rgba(80,80,120,0.18);color:#A5B4D8;font-size:0.9em;'>"
                f"<b>{tr(self.config, 'system_prefix')}:</b> {text}</div>"
            )
            self.history.setHtml(html + app_text)
        else:
            add_message(self.current_chat_data, "system", text)
            save_chat(self.current_chat_file, self.current_chat_data)
            self.refresh_history()

    # -----------------------------
    # Модели
    # -----------------------------

    def _model_edit_dialog(self, key: str | None = None) -> tuple[bool, str, str, str]:
        dialog = ThemedDialog(self, tr(self.config, "models_title"), width=480)
        layout = dialog.body_layout
        form = QFormLayout()

        short_edit = QLineEdit()
        id_edit = QLineEdit()
        label_edit = QLineEdit()





        form.addRow("Key:", short_edit)
        form.addRow("ID:", id_edit)
        form.addRow("Label:", label_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        if self.config.get("ui", {}).get("language", "ru") == "ru":
            buttons.button(QDialogButtonBox.Ok).setText("Сохранить")
            buttons.button(QDialogButtonBox.Cancel).setText("Отмена")
        dialog.footer_layout.addWidget(buttons)
        dialog.footer.show()

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        if key is not None:
            models_cfg = self.config.get("models", {})
            info = models_cfg.get(key, {})
            if isinstance(info, dict):
                short_edit.setText(key)
                id_edit.setText(info.get("id", ""))
                label_edit.setText(info.get("label", key))

        result = dialog.exec()
        if result != QDialog.Accepted:
            return False, "", "", ""

        short_key = short_edit.text().strip()
        model_id = id_edit.text().strip()
        label = label_edit.text().strip()

        if not short_key or not model_id or not label:
            QMessageBox.warning(self, tr(self.config, "error"), tr(self.config, "error_fields_required"))
            return False, "", "", ""

        return True, short_key, model_id, label

    def add_model_dialog(self):
        ok, short_key, model_id, label = self._model_edit_dialog()
        if not ok:
            return

        models_cfg = self.config.get("models", {})
        if short_key in models_cfg:
            QMessageBox.warning(
                self,
                tr(self.config, "error"),
                f"Model '{short_key}' already exists.",
            )
            return

        models_cfg[short_key] = {"id": model_id, "label": label, "provider": "ollama" if self.model_provider_tabs.currentIndex() == 1 else "openrouter"}
        self.config["models"] = models_cfg
        save_config(self.config)
        self.load_models_and_prompts()

    def on_model_edit_requested(self, item: QListWidgetItem):
        key = item.data(Qt.UserRole)
        ok, short_key, model_id, label = self._model_edit_dialog(key)
        if not ok:
            return

        models_cfg = self.config.get("models", {})
        original_model_info = models_cfg.get(key, {})

        if short_key != key:
            if short_key in models_cfg:
                QMessageBox.warning(
                    self,
                    tr(self.config, "error"),
                    f"Model '{short_key}' already exists.",
                )
                return
            models_cfg.pop(key, None)
            if self.current_chat_data and self.current_chat_data.get("model") == key:
                self.current_chat_data["model"] = short_key
                if self.current_chat_file:
                    save_chat(self.current_chat_file, self.current_chat_data)
            if self.current_model_key == key:
                self.current_model_key = short_key

        old_info = original_model_info
        models_cfg[short_key] = {**(old_info if isinstance(old_info, dict) else {}), "id": model_id, "label": label}
        self.config["models"] = models_cfg
        save_config(self.config)
        self.load_models_and_prompts()

    def delete_selected_model(self):
        item = self.models_list.currentItem()
        if not item:
            return

        key = item.data(Qt.UserRole)
        if not key or item.isHidden():
            return

        if key == self.config.get("default_model"):
            QMessageBox.warning(
                self,
                tr(self.config, "error"),
                tr(self.config, "cannot_delete_default_model"),
            )
            return

        reply = QMessageBox.question(
            self,
            tr(self.config, "delete_model_title"),
            tr(self.config, "delete_model_question").format(name=key),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        models_cfg = self.config.get("models", {})
        if key in models_cfg:
            models_cfg.pop(key)

        self.config["models"] = models_cfg
        save_config(self.config)

        if self.current_chat_data and self.current_chat_data.get("model") == key:
            default_model = self.config.get("default_model")
            self.current_chat_data["model"] = default_model
            if self.current_chat_file:
                save_chat(self.current_chat_file, self.current_chat_data)
            self.current_model_key = default_model

        self.load_models_and_prompts()

    # -----------------------------
    # Промпты
    # -----------------------------

    def _prompt_edit_dialog(self, key: str | None = None) -> tuple[bool, str, str, str]:
        dialog = ThemedDialog(self, tr(self.config, "prompts_title"), width=520, height=380)
        layout = dialog.body_layout
        form = QFormLayout()

        short_edit = QLineEdit()
        label_edit = QLineEdit()
        text_edit = QTextEdit()





        form.addRow("Key:", short_edit)
        form.addRow("Label:", label_edit)
        layout.addLayout(form)
        layout.addWidget(text_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        if self.config.get("ui", {}).get("language", "ru") == "ru":
            buttons.button(QDialogButtonBox.Ok).setText("Сохранить")
            buttons.button(QDialogButtonBox.Cancel).setText("Отмена")
        dialog.footer_layout.addWidget(buttons)
        dialog.footer.show()

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        if key is not None:
            prompts_cfg = self.config.get("prompts", {})
            info = prompts_cfg.get(key, {})
            if isinstance(info, dict):
                short_edit.setText(key)
                label_edit.setText(info.get("label", key))
                text_edit.setPlainText(info.get("text", ""))

        result = dialog.exec()
        if result != QDialog.Accepted:
            return False, "", "", ""

        short_key = short_edit.text().strip()
        label = label_edit.text().strip()
        text = text_edit.toPlainText().strip()

        if not short_key or not label:
            QMessageBox.warning(
                self,
                tr(self.config, "error"),
                tr(self.config, "error_prompt_fields_required"),
            )
            return False, "", "", ""

        return True, short_key, label, text

    def add_prompt_dialog(self):
        ok, short_key, label, text = self._prompt_edit_dialog()
        if not ok:
            return

        prompts_cfg = self.config.get("prompts", {})
        if short_key in prompts_cfg:
            QMessageBox.warning(
                self,
                tr(self.config, "error"),
                f"Prompt '{short_key}' already exists.",
            )
            return

        prompts_cfg[short_key] = {"label": label, "text": text}
        self.config["prompts"] = prompts_cfg
        save_config(self.config)
        self.load_models_and_prompts()

    def on_prompt_edit_requested(self, item: QListWidgetItem):
        key = item.data(Qt.UserRole)
        ok, short_key, label, text = self._prompt_edit_dialog(key)
        if not ok:
            return

        prompts_cfg = self.config.get("prompts", {})

        if short_key != key:
            if short_key in prompts_cfg:
                QMessageBox.warning(
                    self,
                    tr(self.config, "error"),
                    f"Prompt '{short_key}' already exists.",
                )
                return
            prompts_cfg.pop(key, None)
            if self.current_chat_data and self.current_chat_data.get("prompt") == key:
                self.current_chat_data["prompt"] = short_key
                if self.current_chat_file:
                    save_chat(self.current_chat_file, self.current_chat_data)
            if self.current_prompt_key == key:
                self.current_prompt_key = short_key

        prompts_cfg[short_key] = {"label": label, "text": text}
        self.config["prompts"] = prompts_cfg
        save_config(self.config)
        self.load_models_and_prompts()

    def delete_selected_prompt(self):
        item = self.prompts_list.currentItem()
        if not item:
            return

        key = item.data(Qt.UserRole)
        if not key:
            return

        if key == self.config.get("default_prompt"):
            QMessageBox.warning(
                self,
                tr(self.config, "error"),
                tr(self.config, "cannot_delete_default_prompt"),
            )
            return

        reply = QMessageBox.question(
            self,
            tr(self.config, "delete_prompt_title"),
            tr(self.config, "delete_prompt_question").format(name=key),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        prompts_cfg = self.config.get("prompts", {})
        if key in prompts_cfg:
            prompts_cfg.pop(key)

        self.config["prompts"] = prompts_cfg
        save_config(self.config)

        if self.current_chat_data and self.current_chat_data.get("prompt") == key:
            default_prompt = self.config.get("default_prompt")
            self.current_chat_data["prompt"] = default_prompt
            if self.current_chat_file:
                save_chat(self.current_chat_file, self.current_chat_data)
            self.current_prompt_key = default_prompt

        self.load_models_and_prompts()

    # -----------------------------
    # Загрузка моделей/промптов и чатов
    # -----------------------------

    def filter_models(self, *args):
        if not hasattr(self, 'models_list'): return
        local = self.model_provider_tabs.currentIndex() == 1
        models = self.config.get('models', {})
        for i in range(self.models_list.count()):
            item = self.models_list.item(i)
            data = models.get(item.data(Qt.UserRole), {})
            item.setHidden((isinstance(data, dict) and data.get('provider') == 'ollama') != local)
        if hasattr(self, 'ollama_button'): self.ollama_button.setVisible(local)

    def load_models_and_prompts(self):
        self.models_list.clear(); self.prompts_list.clear()
        models = self.config.get('models', {})
        current = models.get(self.current_model_key, {})
        self.model_provider_tabs.blockSignals(True)
        self.model_provider_tabs.setCurrentIndex(1 if isinstance(current, dict) and current.get('provider') == 'ollama' else 0)
        self.model_provider_tabs.blockSignals(False)
        for key, info in models.items():
            label = info.get('label', key) if isinstance(info, dict) else str(info)
            item = QListWidgetItem(label); item.setData(Qt.UserRole, key); self.models_list.addItem(item)
            item.setToolTip(label)
            item.setIcon(glyph('layers',{'owl':'#b492fb','nemotron':'#86ca75','free':'#89a5ff','gpt4omini':'#49c7ae'}.get(key,'#98a5c7')))
            if key == self.current_model_key: self.models_list.setCurrentItem(item)
        for key, info in self.config.get('prompts', {}).items():
            label = info.get('label', key) if isinstance(info, dict) else str(info)
            item = QListWidgetItem(label); item.setData(Qt.UserRole, key); self.prompts_list.addItem(item)
            item.setIcon(glyph('pen','#b492fb'))
            if key == self.current_prompt_key: self.prompts_list.setCurrentItem(item)
        self.filter_models()
        if hasattr(self, 'think_mode'): self.update_thinking_control()

    def load_chats_list(self):
        self.chat_list.clear()
        chats = []

        for chat_file in CHATS_DIR.glob("*.json"):
            try:
                with chat_file.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                title = data.get("title") or chat_file.stem
            except Exception:
                title = chat_file.stem

            updated_at = os.path.getmtime(chat_file)
            chats.append({"title": title, "path": str(chat_file), "updated_at": updated_at})

        chats.sort(key=lambda c: c["updated_at"], reverse=True)

        for chat in chats:
            item = QListWidgetItem(chat["title"])
            item.setData(Qt.UserRole, chat["path"])
            item.setIcon(glyph('chat','#8995bb'))
            self.chat_list.addItem(item)
            if self.current_chat_file == Path(chat['path']): self.chat_list.setCurrentItem(item)

    def auto_open_first_chat(self):
        if self.chat_list.count() > 0:
            first_item = self.chat_list.item(0)
            self.chat_list.setCurrentItem(first_item)
            self.on_chat_selected(first_item)

    def create_new_chat(self):
        from core import create_chat, save_chat, chat_file_path

        chat_data = create_chat()
        new_file = CHATS_DIR / ("chat_" + uuid.uuid4().hex + ".json")
        save_chat(new_file, chat_data)

        self.load_chats_list()
        for i in range(self.chat_list.count()):
            item = self.chat_list.item(i)
            if Path(item.data(Qt.UserRole)) == new_file:
                self.chat_list.setCurrentItem(item)
                self.on_chat_selected(item)
                break

    def delete_selected_chat(self):
        if self._active_thread:
            return
        item = self.chat_list.currentItem()
        if not item:
            return

        path = Path(item.data(Qt.UserRole))
        if not path.exists():
            return

        reply = QMessageBox.question(
            self,
            tr(self.config, "delete_chat_title"),
            tr(self.config, "delete_chat_question").format(name=pretty_name(path)),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            path.unlink()
        except Exception as e:
            QMessageBox.warning(self, tr(self.config, "error"), f"{e}")
            return

        if self.current_chat_file and self.current_chat_file == path:
            self.current_chat_file = None
            self.current_chat_data = None
            self.chat_title_label.setText(tr(self.config, "no_chat"))
            self.history.clear()

        self.load_chats_list()
        self.projects.pop(path,None)
        self.auto_open_first_chat()
        if not self.current_chat_file: self.create_new_chat()

    def rename_selected_chat(self):
        if self._active_thread:
            return
        item = self.chat_list.currentItem()
        if not item:
            return

        old_path = Path(item.data(Qt.UserRole))
        try:
            chat_data = load_chat(old_path)
        except Exception:
            QMessageBox.warning(self, tr(self.config, "error"), tr(self.config, "error_load_chat"))
            return

        old_title = chat_data.get("title", pretty_name(old_path))

        new_title, ok = QInputDialog.getText(
            self,
            tr(self.config, "rename_chat_title"),
            tr(self.config, "rename_chat_label"),
            text=old_title,
        )
        if not ok:
            return

        new_title = new_title.strip()
        if not new_title:
            return

        new_path = rename_chat(old_path, new_title)
        chat_data["title"] = new_title
        save_chat(new_path, chat_data)

        if self.current_chat_file and self.current_chat_file == old_path:
            self.current_chat_file = new_path
            self.current_chat_data = chat_data
            self.chat_title_label.setText(new_title)

        self.load_chats_list()
        for i in range(self.chat_list.count()):
            it = self.chat_list.item(i)
            if Path(it.data(Qt.UserRole)) == new_path:
                self.chat_list.setCurrentItem(it)
                break

    def on_chat_rename_requested(self, item: QListWidgetItem):
        self.chat_list.setCurrentItem(item)
        self.rename_selected_chat()

    def on_chat_selected(self, item: QListWidgetItem):
        chat_file = item.data(Qt.UserRole)
        chat_data = load_chat(chat_file)
        self.current_chat_file = Path(chat_file)
        self.current_chat_data = chat_data
        self.mode(self.current_chat_file in self.projects, prompt=False)

        self.current_model_key = chat_data.get("model", self.config.get("default_model", "gpt4mini"))
        self.current_prompt_key = chat_data.get("prompt", self.config.get("default_prompt", "default"))

        self.load_models_and_prompts()
        self.think_mode.blockSignals(True)
        self.think_mode.setChecked(chat_data.get("thinking_mode") == "on")
        self.think_mode.blockSignals(False)
        self.update_thinking_control()
        self.update_wait_status()

        title = chat_data.get("title", pretty_name(chat_file))
        self.chat_title_label.setText(title)
        self.refresh_history()

    # -----------------------------
    # Отрисовка истории (сообщения)
    # -----------------------------

    def capability_key(self):
        info = self.config.get('models', {}).get(self.current_model_key, {})
        provider = 'ollama' if isinstance(info, dict) and info.get('provider') == 'ollama' else 'openrouter'
        model_id = info.get('id', '') if isinstance(info, dict) else str(info or '')
        url = self.config.get('ollama_url', 'http://127.0.0.1:11434') if provider == 'ollama' else ''
        return provider, model_id, url

    def update_thinking_control(self):
        provider, model_id, url = self.capability_key()
        key = json.dumps([provider, model_id, url])
        result = self._capabilities.get(key)
        # Until capability is known, Ollama can be switched manually; OpenRouter is not forced.
        supported, mandatory = result if result is not None else (provider == 'ollama', False)
        self.think_mode.setVisible(bool(model_id and supported))
        self.think_mode.setEnabled(not mandatory)
        self.think_mode.blockSignals(True)
        self.think_mode.setChecked(True if mandatory else (self.current_chat_data or {}).get('thinking_mode') == 'on')
        self.think_mode.blockSignals(False)
        if not model_id or key in self._cap_pending or key in self._capabilities: return
        self._cap_pending.add(key)
        dispatcher = self._cap_dispatcher
        def run():
            try: result = detect_thinking_capability(provider, model_id, url)
            except Exception: result = None
            try: dispatcher.ready.emit(key, result)
            except RuntimeError: pass
        threading.Thread(target=run, daemon=True).start()

    def capability_ready(self, key, result):
        self._cap_pending.discard(key)
        if result is not None: self._capabilities[key] = result
        if key != json.dumps(list(self.capability_key())): return
        # Do not immediately retry on failures.
        if result is None: return
        self.update_thinking_control()

    def thinking_mode_changed(self, enabled):
        if self.current_chat_data and self.current_chat_file:
            self.current_chat_data['thinking_mode'] = 'on' if enabled else 'off'
            save_chat(self.current_chat_file, self.current_chat_data)

    def effective_thinking_mode(self):
        key = json.dumps(list(self.capability_key()))
        provider = self.capability_key()[0]
        capability = self._capabilities.get(key)
        if capability is None and provider != 'ollama': return None
        if capability is not None and (not capability[0] or capability[1]): return None
        return 'on' if self.think_mode.isChecked() else 'off'

    def update_wait_status(self):
        waiting = bool(getattr(self, '_active_thread', None) and getattr(self, '_request_waiting', False) and self.current_chat_file == getattr(self, '_request_path', None))
        self.wait_label.setVisible(waiting)
        if waiting:
            seconds = max(0, int(time.monotonic() - self._request_started_clock))
            ru = self.config.get('ui', {}).get('language', 'ru') == 'ru'
            label = ('Остановка' if getattr(self, '_stopping', False) else 'Ожидание отклика модели') if ru else ('Stopping' if getattr(self, '_stopping', False) else 'Waiting for model')
            self.wait_label.setText(f'{label} · {seconds} с' if ru else f'{label} · {seconds} s')

    @staticmethod
    def model_display_name(info, key=''):
        if isinstance(info, dict): label = str(info.get('label') or info.get('id') or key)
        else: label = str(info or key)
        for prefix in ('Ollama · ', 'OpenRouter · '):
            if label.startswith(prefix): label = label[len(prefix):]
        if '/' in label and ' ' not in label: label = label.rsplit('/', 1)[-1]
        return label or 'Ассистент'

    def history_link_clicked(self, url):
        if url.scheme() != 'think': return
        try: index = int(url.path())
        except ValueError: return
        key = (str(self.current_chat_file), index)
        if key in self._expanded_thinking: self._expanded_thinking.remove(key)
        else: self._expanded_thinking.add(key)
        self.refresh_history()

    @staticmethod
    def display_time(raw):
        if not raw or not isinstance(raw, str): return ''
        try:
            dt = datetime.fromisoformat(raw.replace('Z', '+00:00'))
            # Ранние версии записывали UTC без суффикса; новые сохраняют смещение.
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone().strftime('%H:%M')
        except (ValueError, OverflowError): return ''

    def refresh_history(self):
        from html import escape
        from PySide6.QtGui import QColor
        import markdown, bleach
        self.welcome.fit()
        if not self.current_chat_data:
            self.history.clear(); return
        ui = self.config.get('ui', {})
        font_size = int(ui.get('panel_font_sizes', {}).get('center', ui.get('font_size', 11)) * 1.35)
        palette = PALETTES.get(ui.get('palette', DEFAULT_PALETTE_KEY), PALETTES[DEFAULT_PALETTE_KEY])
        primary, secondary = palette['text_primary'], palette['text_secondary']
        user_color = palette['accent']
        bot_color = palette['accent_neon']
        a, b = QColor(user_color), QColor(bot_color)
        if abs(a.red()-b.red()) + abs(a.green()-b.green()) + abs(a.blue()-b.blue()) < 100:
            bot_color = primary
        bar = self.history.verticalScrollBar(); previous = bar.value(); at_end = previous >= bar.maximum() - 20
        parts = [f'<html><head><style>body {{ font-family:Segoe UI; font-size:{font_size}px; color:{primary}; }} p {{ margin-top:6px; margin-bottom:6px; }} pre {{ background-color:#202437; padding:10px; white-space:pre-wrap; }} code {{ font-family:Consolas,monospace; }} blockquote {{ border-left:3px solid {palette["accent"]}; margin-left:8px; padding-left:10px; }} th,td {{ padding:5px; border:1px solid {secondary}; }}</style></head><body>']
        messages = list(self.current_chat_data.get('messages', []))
        live_added = False
        if getattr(self, '_active_thread', None) and getattr(self, '_request_path', None) == self.current_chat_file and (getattr(self, '_partial', '') or getattr(self, '_thinking_partial', '')):
            messages.append({'role':'assistant', 'content':self._partial, 'thinking':self._thinking_partial, 'created_at':self._first_answer_at or self._request_started_at, 'model_label':self._request_model_label})
            live_added = True
        for index, msg in enumerate(messages):
            is_live = live_added and index == len(messages) - 1
            role = msg.get('role'); value = msg.get('content', '')
            stamp = self.display_time(msg.get('created_at'))
            if stamp:
                duration = msg.get('generation_seconds')
                extra = f' · {duration:.1f} с' if role == 'assistant' and isinstance(duration, (int,float)) and duration >= 0 else ''
                parts.append(f'<p align="center" style="color:{secondary}; font-size:85%; margin-top:16px; margin-bottom:8px;">{escape(stamp + extra)}</p>')
            if role == 'system':
                parts.append(f'<p align="center" style="color:{secondary}; margin:10px 25px;">{escape(str(value)).replace(chr(10), "<br>")}</p>')
                continue
            title = tr(self.config, 'you_prefix') if role == 'user' else (msg.get('model_label') or ('Ассистент' if ui.get('language', 'ru') == 'ru' else 'Assistant')) if role == 'assistant' else str(role or '')
            color = user_color if role == 'user' else bot_color
            parts.append(f'<p style="color:{color}; margin-top:12px; margin-bottom:6px;"><b>{escape(title)}</b></p>')
            thought = msg.get('thinking', '')
            if isinstance(thought, str) and thought:
                expanded = (str(self.current_chat_file), index) in self._expanded_thinking
                arrow = '▾' if expanded else '▸'
                ru = ui.get('language', 'ru') == 'ru'
                text = ('Скрыть мышление' if expanded else 'Показать мышление') if ru else ('Hide thinking' if expanded else 'Show thinking')
                parts.append(f'<p><a href="think:{index}" style="color:{secondary}; text-decoration:none;">{arrow} {text}</a></p>')
                if expanded:
                    parts.append(f'<blockquote style="color:{secondary};">{escape(thought).replace(chr(10), "<br>")}</blockquote>')
            if isinstance(value, dict) and value.get('type') == 'image':
                try: content = '<p><img src="' + escape(Path(value.get('path', '')).resolve().as_uri(), quote=True) + '" width="320"></p>'
                except ValueError: content = ''
            elif role == 'assistant' and is_live:
                content = '<p>' + escape(str(value)).replace('\n','<br>') + '</p>' if value else ''
            elif role == 'assistant':
                parser = markdown.Markdown(extensions=['fenced_code', 'tables', 'sane_lists', 'nl2br'])
                parser.preprocessors.deregister('html_block'); parser.inlinePatterns.deregister('html')
                rendered = parser.convert(str(value))
                content = bleach.clean(rendered, tags=['p','br','strong','em','b','i','code','pre','ul','ol','li','blockquote','h1','h2','h3','h4','h5','h6','hr','table','thead','tbody','tr','th','td','a'], attributes={'a':['href','title']}, protocols=['http','https','mailto'], strip=True)
            else: content = '<p>' + escape(str(value)).replace('\n','<br>') + '</p>'
            parts.append(content)
            if not is_live: parts.append('<p style="margin-bottom:14px;"></p>')
        parts.append('</body></html>')
        self.history.setHtml(''.join(parts))
        bar.setValue(bar.maximum() if at_end else previous)

    def on_model_selected(self, item: QListWidgetItem):
        key = item.data(Qt.UserRole)
        if not key:
            return
        self.current_model_key = key
        self.update_thinking_control()

        if self.current_chat_data and self.current_chat_file:
            self.current_chat_data["model"] = key
            save_chat(self.current_chat_file, self.current_chat_data)

    def on_prompt_selected(self, item: QListWidgetItem):
        key = item.data(Qt.UserRole)
        if not key:
            return
        self.current_prompt_key = key

        if self.current_chat_data and self.current_chat_file:
            self.current_chat_data["prompt"] = key
            save_chat(self.current_chat_file, self.current_chat_data)

    # -----------------------------
    # Команды и отправка сообщений
    # -----------------------------

    def handle_command(self, text: str) -> bool:
        cmd = text.strip()
        cmd_lower = cmd.lower()

        if cmd_lower == "/help":
            self.print_system_message(tr(self.config, "help_text").format(n=self.max_history))
            return True

        if cmd_lower == "/stats":
            from core import get_chat_stats

            stats = get_chat_stats(self.current_chat_data)
            lines = [
                tr(self.config, "stats_name").format(title=stats["title"]),
                tr(self.config, "stats_total").format(n=stats["total_messages"]),
                tr(self.config, "stats_user").format(n=stats["user_messages"]),
                tr(self.config, "stats_assistant").format(n=stats["assistant_messages"]),
                tr(self.config, "stats_created").format(dt=stats["created_at"]),
                tr(self.config, "stats_last").format(dt=stats["last_message_at"]),
            ]
            self.print_system_message(tr(self.config, "stats_title") + "\n" + "\n".join(lines))
            return True

        if cmd_lower == "/trim":
            trim_messages(self.current_chat_data, self.max_history)
            save_chat(self.current_chat_file, self.current_chat_data)
            self.refresh_history()
            self.print_system_message(
                tr(self.config, "chat_history_trimmed").format(n=self.max_history),
                save=True,
            )
            return True

        if cmd_lower == "/clear":
            if not self.current_chat_data or not self.current_chat_file:
                return True

            reply = QMessageBox.question(
                self,
                tr(self.config, "chat_cleared_title"),
                tr(self.config, "chat_cleared_question"),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return True

            self.current_chat_data["messages"] = []
            save_chat(self.current_chat_file, self.current_chat_data)
            self.refresh_history()
            self.print_system_message(
                tr(self.config, "chat_history_cleared"),
                save=True,
            )
            return True

        if cmd_lower == "/git":
            self.print_system_message(tr(self.config, "git_not_configured"))
            return True

        if cmd_lower == "/info":
            if not INFO_FILE.exists():
                self.print_system_message(tr(self.config, "info_not_found"))
                return True
            try:
                text = INFO_FILE.read_text(encoding="utf-8")
            except Exception as e:
                self.print_system_message(tr(self.config, "info_read_error").format(err=e))
                return True

            self.print_system_message(text, save=False)
            return True

        self.print_system_message(tr(self.config, "unknown_command").format(cmd=text))
        return True

    def eventFilter(self, obj, event):
        if event.type()==QEvent.Resize and hasattr(self, 'welcome') and obj is self.history.viewport():
            self.welcome.fit()
        return super().eventFilter(obj,event)

    def open_noca(self):
        if self.noca_panel is None: self.noca_panel = NocaPanel(self)
        self.noca_panel.show(); self.noca_panel.raise_(); self.noca_panel.activateWindow()

    def pick_project(self):
        directory = NativeFolderDialog.getExistingDirectory(self, 'Vector AI · Project')
        if not directory: return False
        try: root = Workspace(directory).root
        except (ValueError, OSError) as e:
            QMessageBox.warning(self,'Vector AI',str(e)); return False
        self.projects[self.current_chat_file] = root
        self.mode(True, prompt=False)
        return True

    def mode(self, agent, prompt=True):
        ru = self.config['ui']['language']=='ru'
        if agent and not self.projects.get(self.current_chat_file):
            if prompt and self.pick_project(): return
            agent = False
        if not agent: self.projects.pop(self.current_chat_file,None)
        self.agent_button.setChecked(agent); self.chat_button.setChecked(not agent)
        self.folder_button.setVisible(agent)
        if agent:
            root = self.projects[self.current_chat_file]
            self.folder_button.setText(root.name[:24]); self.folder_button.setToolTip(str(root))
        self.input_field.setPlaceholderText((('Задача для проекта…' if ru else 'Project task…') if agent else ('Сообщение для Vector…' if ru else 'Message Vector…'))+'     Shift + Enter ↵')
        self.welcome.refresh()

    def review_change(self,path,diff,reply):
        try:
            if not self._stream_worker.stop.is_set(): reply['accepted'] = review(self,path,diff)
        finally: reply['ready'].set()

    def send_message(self):
        text = self.input_field.text().strip()
        if not text or not self.current_chat_data or not self.current_chat_file or self._active_thread:
            return
        if text.startswith('/') and self.handle_command(text):
            self.input_field.clear(); return
        info = self.config.get('models', {}).get(self.current_model_key)
        if not info:
            QMessageBox.warning(self, tr(self.config, 'error'), 'Выберите модель.'); return
        directory = self.projects.get(self.current_chat_file) if self.agent_button.isChecked() else None
        if directory:
            provider = self.config.get('ollama_url','Ollama') if isinstance(info,dict) and info.get('provider')=='ollama' else 'OpenRouter · облачная модель'
            consent = NativeMessage(self); consent.setWindowTitle('Vector AI · Агент'); consent.setTextFormat(Qt.PlainText)
            consent.setText(f'Разрешить чтение проекта для этой задачи?\n\n{directory}\n→ {provider} · {self.model_display_name(info,self.current_model_key)}\n\nСписок файлов и фрагменты кода будут отправлены модели. Не выбирайте проекты с секретами. Каждая правка потребует подтверждения.')
            consent.setStandardButtons(NativeMessage.Yes | NativeMessage.No); consent.setDefaultButton(NativeMessage.No)
            if consent.exec()!=NativeMessage.Yes: return
        add_message(self.current_chat_data, 'user', text)
        if self.current_chat_data.get('title') in ('', 'chat', 'Новый чат'):
            self.current_chat_data['title'] = auto_title_from_message(text)
            self.chat_title_label.setText(self.current_chat_data['title'])
        save_chat(self.current_chat_file, self.current_chat_data)
        self.input_field.clear()
        prompt = self.config.get('prompts', {}).get(self.current_prompt_key, {})
        system = prompt.get('text', '') if isinstance(prompt, dict) else ''
        messages = [m for m in self.current_chat_data.get('messages', []) if m.get('role') in ('user', 'assistant') and (m.get('content') or isinstance(m.get('content'), dict))][-max(1, int(self.max_history)):]
        messages = ([{'role': 'system', 'content': system}] if system else []) + messages
        self._request_path = self.current_chat_file
        self._request_model_label = self.model_display_name(info, self.current_model_key)
        self._request_waiting = True
        self._stopping = False
        self._partial = ''
        self._thinking_partial = ''
        self._request_started_at = datetime.now().astimezone().isoformat(timespec='seconds')
        self._first_answer_at = None
        self._request_started_clock = time.monotonic()
        self._active_thread = QThread(self)
        self._stream_worker = StreamWorker(copy.deepcopy(self.config), copy.deepcopy(info), copy.deepcopy(messages), self.effective_thinking_mode())
        if directory:
            self._request_model_label += ' · '+directory.name
            self._stream_worker.directory = directory
            self._stream_worker.review_requested.connect(self.review_change)
        for button in (self.agent_button,self.folder_button,self.chat_button): button.setEnabled(False)
        self._stream_worker.moveToThread(self._active_thread)
        self._active_thread.started.connect(self._stream_worker.run)
        self._stream_worker.chunk.connect(self.receive_chunk)
        self._stream_worker.finished.connect(self.complete_request)
        self._stream_worker.finished.connect(self._active_thread.quit)
        self._stream_worker.finished.connect(self._stream_worker.deleteLater)
        self._active_thread.finished.connect(self.finish_thread)
        self._active_thread.finished.connect(self._active_thread.deleteLater)
        self.send_button.setEnabled(False); self.stop_button.setEnabled(True)
        self.attach_button.setEnabled(False)
        self.refresh_history()
        self.history.verticalScrollBar().setValue(self.history.verticalScrollBar().maximum())
        self.update_wait_status(); self.wait_timer.start()
        self._active_thread.start()

    def receive_chunk(self, kind, text):
        from PySide6.QtGui import QTextCursor, QTextCharFormat, QColor
        if self._request_waiting:
            self._request_waiting = False
            self.wait_timer.stop()
            self.update_wait_status()
        had_answer = bool(self._partial)
        had_thinking = bool(self._thinking_partial)
        had_live = had_answer or had_thinking
        if kind == 'thinking':
            self._thinking_partial += text
        else:
            if self._first_answer_at is None:
                self._first_answer_at = datetime.now().astimezone().isoformat(timespec='seconds')
            self._partial += text
        if self.current_chat_file != self._request_path:
            return
        # Создать карточку ответа один раз; последующие фрагменты добавлять в документ.
        if not had_live or (kind == 'thinking' and not had_thinking and had_answer):
            self.refresh_history()
            return
        if kind == 'thinking':
            live_index = len(self.current_chat_data.get('messages', []))
            expanded = (str(self.current_chat_file), live_index) in self._expanded_thinking
            if not expanded or had_answer:
                return
        bar = self.history.verticalScrollBar()
        at_end = bar.value() >= bar.maximum() - 20
        previous = bar.value()
        cursor = QTextCursor(self.history.document())
        cursor.movePosition(QTextCursor.End)
        if kind == 'answer' and not had_answer:
            # Мышление было последним видимым блоком; ответ — отдельный абзац.
            cursor.insertBlock()
        fmt = QTextCharFormat(cursor.charFormat())
        fmt.setAnchor(False)
        fmt.setFontWeight(400)
        palette_key = self.config.get('ui', {}).get('palette', DEFAULT_PALETTE_KEY)
        palette = PALETTES.get(palette_key, PALETTES[DEFAULT_PALETTE_KEY])
        fmt.setForeground(QColor(palette['text_secondary'] if kind == 'thinking' else palette['text_primary']))
        cursor.insertText(text, fmt)
        if at_end:
            bar.setValue(bar.maximum())
        else:
            bar.setValue(previous)

    def stop_generation(self):
        if self._active_thread:
            self._stream_worker.stop.set(); self.stop_button.setEnabled(False)
            self._stopping = True; self.update_wait_status()

    def complete_request(self, error, stopped):
        self._request_waiting = False
        self.wait_timer.stop(); self.update_wait_status()
        path = self._request_path
        if path.exists():
            try:
                chat = load_chat(path)
                if self._partial.strip() or self._thinking_partial.strip():
                    msg = {'role':'assistant', 'content':self._partial, 'created_at':self._first_answer_at or datetime.now().astimezone().isoformat(timespec='seconds'), 'generation_seconds':round(time.monotonic() - self._request_started_clock, 1), 'model_label':self._request_model_label}
                    if self._thinking_partial: msg['thinking'] = self._thinking_partial
                    if stopped: msg['interrupted'] = True
                    chat.setdefault('messages', []).append(msg)
                    save_chat(path, chat)
                if self.current_chat_file == path: self.current_chat_data = chat
            except Exception as e: error = str(e)
        self._partial = ''
        self._thinking_partial = ''
        if error:
            QMessageBox.warning(self, tr(self.config, 'error'), error)
        self.refresh_history()
        self.load_chats_list()

    def finish_thread(self):
        self._active_thread = None
        for button in (self.agent_button,self.folder_button,self.chat_button): button.setEnabled(True)
        self.send_button.setEnabled(True); self.stop_button.setEnabled(False); self.attach_button.setEnabled(True)
        self.update_wait_status()

    def closeEvent(self, event):
        if self._active_thread or self._ollama_thread or (self.noca_panel and self.noca_panel.process.state()!=QProcess.ProcessState.NotRunning):
            QMessageBox.information(self, tr(self.config, 'app_title'), 'Дождитесь завершения текущего запроса.')
            event.ignore(); return
        super().closeEvent(event)

    def add_ollama_models(self):
        url, ok = QInputDialog.getText(self, 'Ollama', 'URL:', text=self.config.get('ollama_url', 'http://127.0.0.1:11434'))
        if not ok: return
        url = url.strip().rstrip('/')
        if not url.startswith(('http://', 'https://')):
            QMessageBox.warning(self, 'Ollama', 'URL должен начинаться с http:// или https://'); return
        self.config['ollama_url'] = url; save_config(self.config)
        self.ollama_button.setEnabled(False)
        self._ollama_thread = QThread(self)
        self._ollama_worker = OllamaWorker(url); self._ollama_worker.moveToThread(self._ollama_thread)
        self._ollama_thread.started.connect(self._ollama_worker.run)
        self._ollama_worker.finished.connect(self.ollama_found)
        self._ollama_worker.finished.connect(self._ollama_thread.quit)
        self._ollama_worker.finished.connect(self._ollama_worker.deleteLater)
        self._ollama_thread.finished.connect(self.ollama_thread_finished)
        self._ollama_thread.finished.connect(self._ollama_thread.deleteLater)
        self._ollama_thread.start()

    def auto_discover_ollama(self):
        if self._ollama_thread: return
        url = self.config.get('ollama_url', 'http://127.0.0.1:11434')
        self._ollama_thread = QThread(self)
        self._ollama_worker = OllamaWorker(url)
        self._ollama_worker.moveToThread(self._ollama_thread)
        self._ollama_thread.started.connect(self._ollama_worker.run)
        self._ollama_worker.finished.connect(self.auto_models_found)
        self._ollama_worker.finished.connect(self._ollama_thread.quit)
        self._ollama_worker.finished.connect(self._ollama_worker.deleteLater)
        self._ollama_thread.finished.connect(self.ollama_thread_finished)
        self._ollama_thread.finished.connect(self._ollama_thread.deleteLater)
        self._ollama_thread.start()

    def auto_models_found(self, models, error):
        if error: return
        changed = False
        configured = self.config.setdefault('models', {})
        for model in models:
            key = 'ollama:' + model
            already_registered = any(isinstance(info, dict) and info.get('provider') == 'ollama' and info.get('id') == model for info in configured.values())
            if key not in configured and not already_registered:
                configured[key] = {'id': model, 'label': 'Ollama · ' + model, 'provider': 'ollama'}
                changed = True
        if changed:
            tab = self.model_provider_tabs.currentIndex()
            save_config(self.config)
            self.load_models_and_prompts()
            self.model_provider_tabs.setCurrentIndex(tab)

    def ollama_found(self, models, error):
        if error:
            QMessageBox.warning(self, 'Ollama', error); return
        if not models:
            QMessageBox.information(self, 'Ollama', 'Список моделей пуст.'); return
        for model in models:
            key = 'ollama:' + model
            self.config.setdefault('models', {})[key] = {'id': model, 'label': 'Ollama · ' + model, 'provider': 'ollama'}
        save_config(self.config); self.load_models_and_prompts(); self.model_provider_tabs.setCurrentIndex(1)

    def ollama_thread_finished(self):
        self._ollama_thread = None; self.ollama_button.setEnabled(True)

    def send_image(self):
        if not self.current_chat_data or not self.current_chat_file:
            return

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Выбери картинку",
            str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)",
        )
        if not path:
            return

        # сохраняем как «особое» сообщение
        add_message(self.current_chat_data, "user", {"type": "image", "path": path})
        save_chat(self.current_chat_file, self.current_chat_data)
        self.refresh_history()

    def on_model_answer_ready(self, answer: str, error: str):
        # заменяем "Бот думает…" на реальный ответ или ошибку
        msgs = self.current_chat_data.get("messages", [])
        idx = getattr(self, "_thinking_index", None)

        if idx is not None and 0 <= idx < len(msgs) and msgs[idx].get("role") == "assistant":
            if error:
                msgs[idx]["content"] = f"Ошибка: {error}"
            else:
                msgs[idx]["content"] = answer
        else:
            # на всякий случай, если индекс потеряли — просто добавляем новое сообщение
            add_message(self.current_chat_data, "assistant", answer if not error else f"Ошибка: {error}")

        trim_messages(self.current_chat_data, self.max_history)
        if self.current_chat_file:
            save_chat(self.current_chat_file, self.current_chat_data)

        self.refresh_history()
        self.load_chats_list()
        self._thinking_index = None


def main():
    QApplication.setAttribute(Qt.AA_DontUseNativeDialogs, True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = ChatWindow()
    if '--smoke-test' in sys.argv:
        import markdown, bleach, keyring
        markdown.markdown('**ok**', extensions=['fenced_code', 'tables', 'sane_lists', 'nl2br'])
        QTimer.singleShot(100, app.quit)
    else:
        window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()