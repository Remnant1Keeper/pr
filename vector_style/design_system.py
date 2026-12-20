"""Unified theme-aware design token system and modern QSS for Flowchart Builder.

Every surface, button, badge, chart, and dialog reads its palette from the active
application theme so dark and light modes stay cohesive, crisp, and high-contrast.
"""
from __future__ import annotations

from vector_style.icons import indicator_image

DESIGN_VARIANT = "app"
_ACTIVE_TOKENS: dict[str, str] | None = None


def _hex_from_rgb(value) -> str:
    if isinstance(value, (tuple, list)) and len(value) >= 3:
        return "#%02X%02X%02X" % tuple(int(max(0, min(255, x))) for x in value[:3])
    return str(value or "#1A1D24")


def _parse_rgb(hex_color: str) -> tuple[int, int, int]:
    raw = str(hex_color or "").strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) >= 6:
        return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)
    return 110, 145, 255


def _mix_hex(foreground: str, background: str, amount: float) -> str:
    """Blend foreground into background; amount=0 returns background, 1 returns foreground."""
    try:
        fg = _parse_rgb(foreground)
        bg = _parse_rgb(background)
        values = [max(0, min(255, round(bg[i] * (1.0 - amount) + fg[i] * amount))) for i in range(3)]
        return "#%02X%02X%02X" % tuple(values)
    except (TypeError, ValueError):
        return background


def _luminance(hex_color: str) -> float:
    r, g, b = _parse_rgb(hex_color)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def _on_color(bg_hex: str) -> str:
    return "#0D1117" if _luminance(bg_hex) > 0.62 else "#FFFFFF"


def _rgba(hex_color: str, alpha: float) -> str:
    r, g, b = _parse_rgb(hex_color)
    return f"rgba({r},{g},{b},{alpha:.2f})"


def set_app_palette(palette: dict | None) -> None:
    """Derive cohesive, vibrant yet restrained tokens from the active app theme."""
    global _ACTIVE_TOKENS
    if not palette:
        _ACTIVE_TOKENS = None
        apply_qt_palette(None)
        return

    bg = str(palette.get("bg_main", "#111318"))
    surface = _hex_from_rgb(palette.get("bg_panel_rgb", (22, 26, 34)))
    light = bool(palette.get("is_light", _luminance(bg) > 0.65))

    raw_accent = str(palette.get("accent", "#5B8DEF"))
    # Keep accent crisp and recognizable (never muddy it 62% into background!).
    accent = raw_accent if _luminance(raw_accent) < 0.82 else _mix_hex(raw_accent, bg, 0.78)
    accent_hover = _mix_hex("#FFFFFF" if not light else "#000000", accent, 0.14)
    accent_soft = _rgba(accent, 0.14 if light else 0.20)
    on_accent = _on_color(accent)

    raw_secondary = str(palette.get("accent_neon", accent))
    secondary = raw_secondary if _luminance(raw_secondary) < 0.84 else _mix_hex(raw_secondary, bg, 0.72)

    if light:
        surface_alt = _mix_hex("#FFFFFF", surface, 0.55)
        surface_elevated = "#FFFFFF"
        surface_hover = _mix_hex(accent, surface_alt, 0.09)
        surface_pressed = _mix_hex(accent, surface_alt, 0.16)
        border = _mix_hex("#1F2328", surface, 0.16)
        border_strong = _mix_hex("#1F2328", surface, 0.28)
        success = "#1A7F37"
        warning = "#B45309"
        danger = "#CF222E"
        info = "#0969DA"
        cat_learning = "#1A7F37"
        cat_exam = "#CF222E"
        cat_homework = "#8250DF"
        cat_practice = "#0969DA"
        shadow = "rgba(15,23,42,0.08)"
    else:
        surface_alt = _mix_hex("#FFFFFF", surface, 0.05)
        surface_elevated = _mix_hex("#FFFFFF", surface, 0.09)
        surface_hover = _mix_hex(accent, surface_alt, 0.14)
        surface_pressed = _mix_hex(accent, surface_alt, 0.22)
        border = _mix_hex("#FFFFFF", surface, 0.11)
        border_strong = _mix_hex("#FFFFFF", surface, 0.20)
        success = "#3FB950"
        warning = "#E3A008"
        danger = "#F85149"
        info = accent
        cat_learning = "#3FB950"
        cat_exam = "#F85149"
        cat_homework = "#A371F7"
        cat_practice = accent
        shadow = "rgba(0,0,0,0.32)"

    raw_border = str(palette.get("border_soft", ""))
    if raw_border.startswith("#") and not light:
        border = _mix_hex(raw_border, surface, 0.34)

    _ACTIVE_TOKENS = {
        "bg": bg,
        "surface": surface,
        "surface_alt": surface_alt,
        "surface_elevated": surface_elevated,
        "surface_hover": surface_hover,
        "surface_pressed": surface_pressed,
        "border": border,
        "border_strong": border_strong,
        "text": str(palette.get("text_primary", "#F0F3F6" if not light else "#1F2328")),
        "muted": str(palette.get("text_secondary", "#9BA5B4" if not light else "#57606A")),
        "subtle": str(palette.get("text_muted", "#6E7786" if not light else "#7D8590")),
        "accent": accent,
        "accent_hover": accent_hover,
        "accent_soft": accent_soft,
        "on_accent": on_accent,
        "accent_text": accent,
        "secondary": secondary,
        "success": success,
        "success_soft": _rgba(success, 0.14 if light else 0.18),
        "warning": warning,
        "warning_soft": _rgba(warning, 0.14 if light else 0.18),
        "danger": danger,
        "danger_soft": _rgba(danger, 0.13 if light else 0.18),
        "info": info,
        "info_soft": _rgba(info, 0.14 if light else 0.18),
        "cat_learning": cat_learning,
        "cat_exam": cat_exam,
        "cat_homework": cat_homework,
        "cat_practice": cat_practice,
        "track": _mix_hex("#808A98", surface, 0.22 if not light else 0.18),
        "cal_0": _mix_hex("#808A98", surface, 0.13 if not light else 0.12),
        "cal_1": _mix_hex(cat_learning, surface, 0.34 if not light else 0.32),
        "cal_2": _mix_hex(cat_learning, surface, 0.56 if not light else 0.54),
        "cal_3": _mix_hex(cat_learning, surface, 0.78 if not light else 0.78),
        "cal_4": cat_learning,
        "shadow": shadow,
        "is_light": "true" if light else "false",
    }
    apply_qt_palette(_ACTIVE_TOKENS)


def apply_qt_palette(t: dict[str, str] | None) -> None:
    """Keep the real Qt palette in sync with the theme tokens.

    QSS alone is not enough: scroll-area viewports, rich-text fields and native dialogs fall
    back to palette roles. Without this, a light app theme on a dark Windows theme shows dark
    holes (and the other way round) wherever a surface is transparent.
    """
    try:
        from PySide6.QtGui import QColor, QPalette
        from PySide6.QtWidgets import QApplication
    except Exception:  # design tokens stay usable without a running Qt application
        return
    app = QApplication.instance()
    if app is None:
        return
    pal = QPalette()
    if not t:
        app.setPalette(app.style().standardPalette())
        return
    disabled = QColor(t["subtle"])
    for role, key in (
        (QPalette.Window, "surface"), (QPalette.WindowText, "text"), (QPalette.Base, "bg"),
        (QPalette.AlternateBase, "surface_alt"), (QPalette.Text, "text"),
        (QPalette.Button, "surface_alt"), (QPalette.ButtonText, "text"),
        (QPalette.Highlight, "accent"), (QPalette.HighlightedText, "on_accent"),
        (QPalette.ToolTipBase, "surface_elevated"), (QPalette.ToolTipText, "text"),
        (QPalette.PlaceholderText, "muted"), (QPalette.Link, "accent"),
        (QPalette.Mid, "border_strong"), (QPalette.Dark, "border"), (QPalette.Light, "surface_elevated"),
    ):
        pal.setColor(role, QColor(t[key]))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        pal.setColor(QPalette.Disabled, role, disabled)
    app.setPalette(pal)


def tokens(variant: str | None = None) -> dict[str, str]:
    if _ACTIVE_TOKENS is not None:
        return dict(_ACTIVE_TOKENS)
    return {
        "bg": "#0F1218",
        "surface": "#171B24",
        "surface_alt": "#1F2430",
        "surface_elevated": "#262C3B",
        "surface_hover": "#2B3344",
        "surface_pressed": "#343D52",
        "border": "#2E3646",
        "border_strong": "#434E64",
        "text": "#EDF1F7",
        "muted": "#9AA5B6",
        "subtle": "#6E7A8D",
        "accent": "#5B9BFF",
        "accent_hover": "#74ACFF",
        "accent_soft": "rgba(91,155,255,0.20)",
        "on_accent": "#FFFFFF",
        "accent_text": "#5B9BFF",
        "secondary": "#38D9B9",
        "success": "#3FB950",
        "success_soft": "rgba(63,185,80,0.18)",
        "warning": "#E3A008",
        "warning_soft": "rgba(227,160,8,0.18)",
        "danger": "#F85149",
        "danger_soft": "rgba(248,81,73,0.18)",
        "info": "#5B9BFF",
        "info_soft": "rgba(91,155,255,0.18)",
        "cat_learning": "#3FB950",
        "cat_exam": "#F85149",
        "cat_homework": "#A371F7",
        "cat_practice": "#5B9BFF",
        "track": "#2A3140",
        "cal_0": "#222834",
        "cal_1": "#1D4430",
        "cal_2": "#256842",
        "cal_3": "#2F9154",
        "cal_4": "#3FB950",
        "shadow": "rgba(0,0,0,0.32)",
        "is_light": "false",
    }


def workspace_stylesheet(variant: str | None = None) -> str:
    t = tokens(variant)
    return f"""
    QWidget#ProfilePage, QWidget#LearningWorkspace, QWidget#AssignmentsPage, QWidget#ExecutionPanel {{
        background: transparent;
        color: {t['text']};
        font-family: 'Segoe UI';
    }}

    /* ---- Containers & Cards ---- */
    QFrame#WorkspaceTopBar, QFrame#WorkspaceHero, QFrame#ProfileMetricCard,
    QFrame#DashboardPanel, QFrame#ProfileProgressCard, QFrame#ProfileActionPanel,
    QFrame#StudySidebar, QFrame#StudyCard, QFrame#PracticeWorkspace,
    QFrame#ExecutionDetails, QFrame#ExecutionPlayerBar, QFrame#SettingsCard {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 13px;
    }}
    QFrame#WorkspaceHero {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {t['surface_elevated']}, stop:1 {t['surface']});
        border: 1px solid {t['border_strong']};
    }}
    QFrame#ProfileCard {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 11px;
    }}
    QFrame#ProfileCard:hover {{
        background: {t['surface_hover']};
        border-color: {t['accent']};
    }}
    /* Topic cards paint their own state; the list itself stays invisible (no double borders). */
    QFrame#TopicCardIdle {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
    }}
    QFrame#TopicCardIdle:hover, QFrame#TopicCardMastered:hover {{
        background: {t['surface_hover']};
    }}
    QFrame#TopicCardActive {{
        background: {t['accent_soft']};
        border: 1px solid {t['accent']};
        border-radius: 10px;
    }}
    QFrame#TopicCardMastered {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
    }}
    QFrame#TaskCard {{
        background: transparent;
        border: none;
    }}
    QLabel#TaskMark {{
        font-size: 11pt;
        font-weight: 800;
    }}
    QLabel#TaskTitle {{
        color: {t['text']};
        font-weight: 600;
    }}
    QLabel#KpiValue {{
        color: {t['text']};
        font-size: 16pt;
        font-weight: 750;
    }}
    QLabel#KpiCaption {{
        color: {t['muted']};
        font-size: 8pt;
        font-weight: 600;
    }}
    QFrame#SettingStatusRow {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 9px;
    }}
    /* Settings pages and their viewports must be transparent.  Otherwise Qt
       paints a square Window-coloured rectangle inside the rounded dialog. */
    QStackedWidget#SettingsPages, QScrollArea#SettingsPageScroll,
    QScrollArea#SettingsPageScroll > QWidget#qt_scrollarea_viewport,
    QWidget#SettingsPageBody {{
        background: transparent;
        border: none;
    }}
    QFrame#WorkspaceTableFrame {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 6px;
    }}
    QWidget#WorkspaceTableViewport {{
        background: transparent;
        border: none;
    }}
    QTableCornerButton::section {{
        background: transparent;
        border: none;
    }}
    QFrame#ResetConfirm, QFrame#LockBanner, QLabel#LockBanner {{
        background: {t['warning_soft']};
        color: {t['text']};
        border: 1px solid {t['warning']};
        border-radius: 10px;
    }}
    QLabel#LockBanner {{
        padding: 8px 10px;
    }}
    QFrame#InfoBanner, QLabel#InfoBanner {{
        background: {t['info_soft']};
        color: {t['text']};
        border: 1px solid {t['info']};
        border-radius: 10px;
    }}
    QFrame#InfoBanner QLabel {{
        color: {t['text']};
        background: transparent;
        border: none;
    }}
    QLabel#InfoBanner {{
        padding: 9px 11px;
    }}
    QFrame#ExecutionInput {{
        background: {t['surface_elevated']};
        border: 1px solid {t['accent']};
        border-radius: 10px;
    }}
    QFrame#ExecutionDataCard {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 10px;
    }}

    /* ---- Typography ---- */
    QLabel#WorkspaceEyebrow {{
        color: {t['accent']};
        font-size: 8.5pt;
        font-weight: 700;
        letter-spacing: 1.2px;
    }}
    QLabel#WorkspaceTitle {{
        color: {t['text']};
        font-size: 17pt;
        font-weight: 700;
    }}
    QLabel#WorkspaceHeading {{
        color: {t['text']};
        font-size: 12.5pt;
        font-weight: 700;
    }}
    QLabel#WorkspaceSubheading {{
        color: {t['muted']};
        font-size: 9.5pt;
    }}
    QLabel#WorkspaceBody {{
        color: {t['text']};
    }}
    QLabel#WorkspaceMuted, QLabel#MutedText {{
        color: {t['muted']};
    }}
    QLabel#SectionTitle {{
        color: {t['text']};
        font-size: 12pt;
        font-weight: 700;
    }}
    QLabel#CardTitle, QLabel#CourseTitle {{
        color: {t['text']};
        font-weight: 700;
    }}
    QLabel#ProfileName {{
        color: {t['text']};
        font-size: 18pt;
        font-weight: 750;
    }}
    QLabel#ProfileRole {{
        color: {t['muted']};
        font-size: 9.5pt;
    }}
    QLabel#ProfileAvatar {{
        background: transparent;
        border: none;
    }}
    QLabel#MetricMark {{
        color: {t['accent']};
        font-size: 13pt;
        font-weight: 800;
    }}
    QLabel#MetricValue {{
        color: {t['text']};
        font-size: 19pt;
        font-weight: 750;
    }}
    QLabel#MetricLabel {{
        color: {t['muted']};
        font-size: 9pt;
        font-weight: 600;
    }}
    QLabel#MetricFoot {{
        color: {t['subtle']};
        font-size: 8.5pt;
    }}
    QLabel#InlineError {{
        color: {t['danger']};
        font-weight: 600;
    }}

    /* ---- Badges & Pills ---- */
    QLabel#Badge, QLabel#BadgeSuccess, QLabel#BadgeWarning, QLabel#BadgeDanger, QLabel#BadgeAccent {{
        border-radius: 7px;
        padding: 3px 9px;
        font-size: 8.5pt;
        font-weight: 700;
    }}
    QLabel#Badge {{
        color: {t['muted']};
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
    }}
    QLabel#BadgeAccent {{
        color: {t['accent']};
        background: {t['accent_soft']};
        border: 1px solid {t['accent']};
    }}
    QLabel#BadgeSuccess {{
        color: {t['success']};
        background: {t['success_soft']};
        border: 1px solid {t['success']};
    }}
    QLabel#BadgeWarning {{
        color: {t['warning']};
        background: {t['warning_soft']};
        border: 1px solid {t['warning']};
    }}
    QLabel#BadgeDanger {{
        color: {t['danger']};
        background: {t['danger_soft']};
        border: 1px solid {t['danger']};
    }}

    /* ---- Buttons: Clear Primary / Secondary / Ghost / Danger Hierarchy ---- */
    QPushButton#WorkspacePrimary {{
        background: {t['accent']};
        color: {t['on_accent']};
        border: 1px solid {t['accent']};
        border-radius: 9px;
        padding: 7px 16px;
        min-height: 22px;
        font-weight: 700;
    }}
    QPushButton#WorkspacePrimary:hover {{
        background: {t['accent_hover']};
        border-color: {t['accent_hover']};
    }}
    QPushButton#WorkspacePrimary:pressed {{
        background: {t['accent']};
    }}
    QPushButton#WorkspacePrimary:disabled {{
        background: {t['surface_alt']};
        color: {t['subtle']};
        border-color: {t['border']};
    }}
    QPushButton#WorkspaceSecondary {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        padding: 7px 14px;
        min-height: 22px;
        font-weight: 600;
    }}
    QPushButton#WorkspaceSecondary:hover {{
        background: {t['surface_hover']};
        border-color: {t['accent']};
    }}
    QPushButton#WorkspaceSecondary:disabled {{
        color: {t['subtle']};
        background: {t['surface']};
    }}
    QPushButton#WorkspaceDanger {{
        background: transparent;
        color: {t['danger']};
        border: 1px solid {t['danger']};
        border-radius: 9px;
        padding: 7px 14px;
        min-height: 22px;
        font-weight: 650;
    }}
    QPushButton#WorkspaceDanger:hover {{
        background: {t['danger']};
        color: #FFFFFF;
    }}
    QPushButton#TextLinkButton {{
        background: transparent;
        color: {t['accent']};
        border: 1px solid transparent;
        border-radius: 7px;
        text-align: left;
        padding: 5px 9px;
        font-weight: 700;
    }}
    QPushButton#TextLinkButton:hover {{
        background: {t['accent_soft']};
        border-color: {t['accent']};
    }}

    /* ---- Segmented Nav Tabs ---- */
    QToolButton#WorkspaceNavTab, QToolButton#SchemasModeTab {{
        background: transparent;
        color: {t['muted']};
        border: 1px solid transparent;
        border-radius: 9px;
        padding: 7px 14px;
        font-weight: 650;
    }}
    QToolButton#WorkspaceNavTab[compact="true"] {{
        padding: 7px 5px;
        font-size: 9pt;
    }}
    QToolButton#WorkspaceNavTab:hover, QToolButton#SchemasModeTab:hover {{
        background: {t['surface_hover']};
        color: {t['text']};
    }}
    QToolButton#WorkspaceNavTab:checked, QToolButton#SchemasModeTab:checked {{
        background: {t['accent_soft']};
        color: {t['accent']};
        border-color: {t['accent']};
        /* Keep metrics identical to the unchecked state: no button growth. */
        font-weight: 650;
    }}

    /* ---- Execution Player Controls ---- */
    QToolButton#ExecutionPlayButton {{
        background: {t['accent']};
        color: {t['on_accent']};
        border: 1px solid {t['accent']};
        border-radius: 17px;
        min-width: 34px;
        min-height: 34px;
        max-width: 34px;
        max-height: 34px;
        padding: 0px;
    }}
    QToolButton#ExecutionPlayButton:hover {{
        background: {t['accent_hover']};
        border-color: {t['accent_hover']};
    }}
    QToolButton#ExecutionPlayButton:disabled {{
        background: {t['surface_alt']};
        border-color: {t['border']};
    }}
    QToolButton#ExecutionIconButton {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 8px;
        min-width: 30px;
        min-height: 30px;
        padding: 2px 7px;
        font-weight: 650;
    }}
    QToolButton#ExecutionIconButton:hover {{
        background: {t['surface_hover']};
        border-color: {t['accent']};
    }}
    QToolButton#ExecutionIconButton:checked {{
        background: {t['accent_soft']};
        border-color: {t['accent']};
        color: {t['accent']};
    }}
    QToolButton#ExecutionIconButton:disabled {{
        color: {t['subtle']};
        background: {t['surface']};
    }}
    QLabel#ExecutionStatus {{
        color: {t['accent']};
        font-weight: 700;
    }}
    QLabel#ExecutionStepText {{
        color: {t['text']};
        font-size: 9.5pt;
    }}
    QLabel#ExecutionInputPrompt {{
        color: {t['text']};
        font-weight: 700;
    }}
    QLabel#ExecutionSpeedLabel {{
        color: {t['muted']};
        font-size: 8.5pt;
        font-weight: 600;
    }}
    QSlider#ExecutionSpeedSlider::groove:horizontal {{
        height: 5px;
        background: {t['track']};
        border-radius: 2px;
    }}
    QSlider#ExecutionSpeedSlider::sub-page:horizontal {{
        background: {t['accent']};
        border-radius: 2px;
    }}
    QSlider#ExecutionSpeedSlider::handle:horizontal {{
        background: {t['text']};
        border: 2px solid {t['accent']};
        width: 13px;
        height: 13px;
        margin: -5px 0;
        border-radius: 7px;
    }}

    /* ---- Inputs, Combos, Tables, Lists ---- */
    QLineEdit#WorkspaceField, QLineEdit, QSpinBox, QDateTimeEdit {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        padding: 6px 11px;
        selection-background-color: {t['accent']};
        selection-color: {t['on_accent']};
    }}
    QLineEdit#WorkspaceField:focus, QLineEdit:focus, QSpinBox:focus, QDateTimeEdit:focus {{
        border-color: {t['accent']};
    }}
    QComboBox {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 8px;
        padding: 5px 10px;
        min-height: 22px;
    }}
    QComboBox:hover, QComboBox:focus {{
        border-color: {t['accent']};
    }}
    QComboBox QAbstractItemView {{
        background: {t['surface_elevated']};
        color: {t['text']};
        border: 1px solid {t['border_strong']};
        selection-background-color: {t['accent_soft']};
        selection-color: {t['text']};
    }}
    QCheckBox, QRadioButton {{
        color: {t['text']};
        spacing: 8px;
        padding: 3px;
    }}
    /* On/off indicators follow the theme: the accent colour when switched on. */
    QCheckBox::indicator, QRadioButton::indicator, QTreeWidget::indicator, QListWidget::indicator {{
        width: 16px;
        height: 16px;
        border: 1px solid {t['border_strong']};
        border-radius: 4px;
        background: {t['surface_alt']};
    }}
    QRadioButton::indicator {{
        border-radius: 8px;
    }}
    QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
        border-color: {t['accent']};
    }}
    QCheckBox::indicator:checked, QTreeWidget::indicator:checked, QListWidget::indicator:checked {{
        background: {t['accent']};
        border-color: {t['accent']};
        image: url("{indicator_image('check', t['on_accent'])}");
    }}
    QRadioButton::indicator:checked {{
        background: {t['accent']};
        border-color: {t['accent']};
        image: url("{indicator_image('dot', t['on_accent'])}");
    }}
    QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{
        background: {t['surface']};
        border-color: {t['border']};
    }}
    QCheckBox::indicator:checked:disabled {{
        background: {t['border_strong']};
        border-color: {t['border_strong']};
    }}
    QTextBrowser#LessonTheory {{
        background: transparent;
        color: {t['text']};
        border: none;
        padding: 0px;
    }}
    QPlainTextEdit#PracticeCodeEditor, QPlainTextEdit#ExecutionOutput, QTextBrowser#ExecutionOutput {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        padding: 8px;
        font-family: 'Consolas', 'DejaVu Sans Mono', monospace;
    }}
    QTableWidget#ExecutionVariables, QTableWidget#WorkspaceTable {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        gridline-color: {t['border']};
        selection-background-color: {t['surface_hover']};
        selection-color: {t['text']};
        alternate-background-color: {t['surface']};
    }}
    QTableWidget#WorkspaceTable {{
        background: transparent;
        border: none;
        border-radius: 8px;
        gridline-color: transparent;
    }}
    QTableWidget#WorkspaceTable QHeaderView::section {{
        background: {t['surface_alt']};
        border: none;
        border-bottom: 1px solid {t['border']};
    }}
    QTableWidget#ExecutionVariables::item, QTableWidget#WorkspaceTable::item {{
        padding: 6px 8px;
        border: none;
        border-bottom: 1px solid {t['border']};
    }}
    QHeaderView::section {{
        background: {t['surface']};
        color: {t['muted']};
        border: none;
        border-bottom: 1px solid {t['border']};
        padding: 7px 8px;
        font-weight: 700;
    }}
    QListWidget#WorkspaceList {{
        background: transparent;
        border: none;
        outline: none;
    }}
    QListWidget#WorkspaceList::item {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        padding: 8px 10px;
        margin: 2px 0px;
        color: {t['text']};
    }}
    QListWidget#WorkspaceList::item:selected {{
        background: {t['accent_soft']};
        border: 1px solid {t['accent']};
    }}
    QListWidget#TopicList {{
        background: transparent;
        border: none;
        outline: none;
    }}
    QListWidget#TopicList::item {{
        background: transparent;
        border: none;
        padding: 0px;
        margin: 1px 8px 1px 0px;
    }}
    QListWidget#TopicList::item:selected, QListWidget#TopicList::item:hover {{
        background: transparent;
        border: none;
    }}
    QListWidget#AssignmentList {{
        background: transparent;
        border: none;
        outline: none;
    }}
    QListWidget#AssignmentList::item {{
        background: transparent;
        border: none;
        padding: 0px;
        margin: 2px 0px;
    }}
    QListWidget#AssignmentList::item:selected, QListWidget#AssignmentList::item:hover {{
        background: transparent;
        border: none;
    }}
    QFrame#AssignmentRow {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 9px;
    }}
    QFrame#AssignmentRow:hover {{
        background: {t['surface_hover']};
    }}
    QFrame#AssignmentRowActive {{
        background: {t['accent_soft']};
        border: 1px solid {t['accent']};
        border-radius: 9px;
    }}
    QListWidget#TaskList {{
        background: transparent;
        border: none;
        outline: none;
    }}
    QListWidget#TaskList::item {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        padding: 0px;
        margin: 2px 0px;
    }}
    QListWidget#TaskList::item:hover {{
        background: {t['surface_hover']};
    }}
    QListWidget#TaskList::item:selected {{
        background: {t['accent_soft']};
        border: 1px solid {t['accent']};
    }}
    QProgressBar#WorkspaceProgress {{
        background: {t['track']};
        border: none;
        border-radius: 4px;
        min-height: 6px;
        max-height: 6px;
        text-align: center;
    }}
    QProgressBar#WorkspaceProgress::chunk {{
        background: {t['accent']};
        border-radius: 4px;
    }}
    QProgressBar#WorkspaceProgress[done="true"]::chunk {{
        background: {t['success']};
    }}
    QTabWidget#LessonTabs::pane, QTabWidget#SettingsTabs::pane {{
        border: 1px solid {t['border']};
        background: {t['surface']};
        border-radius: 11px;
        top: -1px;
    }}
    QTabBar::tab {{
        background: {t['surface_alt']};
        color: {t['muted']};
        border: 1px solid {t['border']};
        padding: 8px 16px;
        margin-right: 4px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        font-weight: 650;
    }}
    QTabBar::tab:selected {{
        background: {t['accent_soft']};
        color: {t['accent']};
        border-color: {t['accent']};
    }}
    QTabBar::tab:hover:!selected {{
        color: {t['text']};
        background: {t['surface_hover']};
    }}
    QGroupBox#QuestionCard {{
        background: {t['surface_alt']};
        color: {t['text']};
        border: 1px solid {t['border']};
        border-radius: 10px;
        margin-top: 10px;
        padding: 12px;
        font-weight: 650;
    }}
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    /* ---- Quiz deck: one question per page, numbered tabs ---- */
    QFrame#QuizCard {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 13px;
    }}
    QLabel#QuizQuestion {{
        color: {t['text']};
        font-size: 11.5pt;
        font-weight: 700;
    }}
    QLabel#QuizFeedbackOk {{ color: {t['success']}; font-weight: 700; }}
    QLabel#QuizFeedbackBad {{ color: {t['danger']}; font-weight: 700; }}
    QFrame#QuizCard QRadioButton {{
        padding: 7px 4px;
        font-size: 10pt;
    }}
    QFrame#QuizCard QRadioButton:disabled {{
        color: {t['subtle']};
    }}
    QToolButton#QuizTab {{
        background: {t['surface_alt']};
        color: {t['muted']};
        border: 1px solid {t['border']};
        border-radius: 9px;
        min-width: 30px;
        max-width: 30px;
        min-height: 30px;
        max-height: 30px;
        font-weight: 700;
    }}
    QToolButton#QuizTab:hover {{
        border-color: {t['accent']};
        color: {t['text']};
    }}
    QToolButton#QuizTab[state="current"] {{
        background: {t['accent_soft']};
        border-color: {t['accent']};
        color: {t['accent']};
    }}
    QToolButton#QuizTab[state="ok"] {{
        background: {t['success_soft']};
        border-color: {t['success']};
        color: {t['success']};
    }}
    QToolButton#QuizTab[state="bad"] {{
        background: {t['danger_soft']};
        border-color: {t['danger']};
        color: {t['danger']};
    }}
    QLabel#SectionHeader {{
        color: {t['muted']};
        font-size: 8pt;
        font-weight: 700;
        letter-spacing: 1px;
        padding: 10px 4px 2px 14px;
    }}
    QToolTip {{
        background: {t['surface_elevated']};
        color: {t['text']};
        border: 1px solid {t['accent']};
        border-radius: 7px;
        padding: 6px 10px;
    }}
    """
