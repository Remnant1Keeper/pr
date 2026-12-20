"""Vector AI styles using the supplied Flowchart Builder design tokens."""
from vector_style.design_system import set_app_palette, workspace_stylesheet, tokens

def stylesheet(palette, opacity=92):
    set_app_palette(palette)
    t = tokens()
    alpha = max(20, min(100, int(opacity))) * 255 // 100
    r, g, b = palette.get("bg_panel_rgb", (20, 20, 30))
    surface = f"rgba({r}, {g}, {b}, {alpha})"
    return workspace_stylesheet() + f'''
    QLabel#TitleLabel {{ font-size:17px; font-weight:700; }}
    QPushButton#Mode {{ background: transparent; border-color: transparent; color:{t['muted']}; }}
    QPushButton#Mode:hover {{ background: {t['surface_hover']}; }}
    QPushButton#Mode:checked {{ background:{t['accent_soft']}; color:{t['text']}; border-color:{t['accent']}; }}
    QWidget#Welcome, QWidget#Welcome QLabel {{ background: transparent; border:none; }}
    QPushButton#Suggestion {{ padding: 11px 17px; text-align:left; font-size:15px; border-radius:12px; }}
    QPushButton#Suggestion:hover {{ border-color:{t['accent']}; background:{t['accent_soft']}; }}
    QPlainTextEdit#Composer {{ padding:12px; border-radius:14px; }}
    QPushButton#NewChat {{ background:{t['accent_soft']}; color:{t['text']}; border-color:{t['accent']};font-weight:600; }}
    QPushButton#NewChat:hover {{background:{t['surface_hover']};}}
    QWidget#LeftPanel QListWidget, QWidget#RightPanel QListWidget {{border:none; background:transparent; padding:0;}}
    QWidget#LeftPanel QListWidget::item, QWidget#RightPanel QListWidget::item {{ padding:12px 7px; margin:2px 0; }}
    QTextBrowser#ChatHistory {{border:none; background:{t['surface']}; padding:0;}}
    QDialog, QMessageBox, QFileDialog, QInputDialog {{
        background: {t['bg']}; color: {t['text']};
    }}
    QDialog QLabel, QMessageBox QLabel, QFileDialog QLabel {{
        background: transparent; color: {t['text']};
    }}
    QDialogButtonBox {{ background: transparent; border: none; }}
    QPushButton {{
        background: {t['surface_alt']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 9px;
        padding: 6px 12px; min-height: 22px; font-weight: 500;
    }}
    QPushButton:hover {{ background: {t['surface_hover']}; border-color: {t['accent']}; }}
    QPushButton:pressed {{ background: {t['surface_pressed']}; }}
    QPushButton:disabled {{ background: {t['surface']}; color: {t['subtle']}; border-color: {t['border']}; }}
    QPushButton#WorkspacePrimary {{ background: {t['accent']}; color: {t['on_accent']}; border: 1px solid {t['accent']}; }}
    QPushButton#WorkspacePrimary:hover {{ background: {t['accent_hover']}; border-color: {t['accent_hover']}; }}
    QPushButton#WorkspacePrimary:disabled {{ background: {t['surface_alt']}; color: {t['subtle']}; border-color: {t['border']}; }}
    QPushButton#TitleButton, QPushButton#TitleButtonClose {{ min-height: 0px; padding: 2px 8px; }}
    QDialogButtonBox QPushButton:default {{ background: {t['accent']}; color: {t['on_accent']}; border-color: {t['accent']}; }}
    QWidget#TitleBar, QWidget#LeftPanel, QWidget#CenterPanel, QWidget#RightPanel {{
        border: 1px solid {t['border']}; border-radius: 13px;
    }}
    QLabel#ChatsTitle, QLabel#ChatTitleLabel, QLabel#ModelsLabel, QLabel#PromptsLabel {{
        color: {t['text']}; font-weight: 700;
    }}
    QListWidget, QTreeView, QTableView {{
        background: {t['surface_alt']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 9px;
        selection-background-color: {t['accent_soft']}; selection-color: {t['text']};
    }}
    QListWidget::item {{ padding: 8px 10px; border-radius: 7px; }}
    QListWidget::item:hover {{ background: {t['surface_hover']}; }}
    QListWidget::item:selected {{ background: {t['accent_soft']}; color: {t['text']}; border: 1px solid {t['accent']}; }}
    QTextEdit, QPlainTextEdit {{
        background: {t['surface_alt']}; color: {t['text']};
        border: 1px solid {t['border']}; border-radius: 9px; padding: 8px;
        selection-background-color: {t['accent']}; selection-color: {t['on_accent']};
    }}
    QTextEdit:focus, QPlainTextEdit:focus {{ border-color: {t['accent']}; }}
    QTextEdit#ChatHistory {{ background: {t['surface']}; border: 1px solid {t['border']}; }}
    QTabWidget::pane {{ background: transparent; border: none; }}
    QTabBar::tab {{ background: {t['surface_alt']}; color: {t['muted']};
        border: 1px solid {t['border']}; border-radius: 8px; padding: 7px 13px; margin-right: 4px; }}
    QTabBar::tab:selected {{ background: {t['accent_soft']}; color: {t['text']}; border-color: {t['accent']}; }}
    QTabBar::tab:hover:!selected {{ background: {t['surface_hover']}; color: {t['text']}; }}
    QMenu {{ background: {t['surface_elevated']}; color: {t['text']}; border: 1px solid {t['border_strong']}; padding: 5px; }}
    QMenu::item {{ padding: 6px 20px; border-radius: 5px; }}
    QMenu::item:selected {{ background: {t['accent_soft']}; }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {t['border_strong']}; min-height: 24px; border-radius: 4px; }}
    QScrollBar::handle:vertical:hover {{ background: {t['accent']}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle:horizontal {{ background: {t['border_strong']}; min-width: 24px; border-radius: 4px; }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }}
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: transparent; }}
    QHeaderView::section {{ background: {t['surface']}; color: {t['muted']}; border: 1px solid {t['border']}; padding: 5px; }}
    QSplitter::handle {{ background: transparent; }}
    QWidget#LeftPanel, QWidget#CenterPanel, QWidget#RightPanel {{ background-color: {surface}; }}
    QWidget#TitleBar {{ background-color: {surface}; }}
    QListWidget {{ background: transparent; }}
    QTextEdit#ChatHistory {{ background: transparent; }}
    QTabWidget::pane, QTabWidget > QWidget, QTabWidget > QWidget > QWidget {{ background: transparent; }}
    QPlainTextEdit#Composer {{ background: {surface}; border: 1px solid {t['border_strong']}; }}
    QListWidget::item:selected, QListWidget::item:selected:!active {{ background: {t['accent_soft']}; color: {t['text']}; border: 1px solid {t['accent']}; }}
    '''
