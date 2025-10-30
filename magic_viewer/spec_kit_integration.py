"""
Spec Kit integration layer
Provides design system components and theming for Magic Viewer
"""

from PySide6.QtWidgets import (
    QPushButton,
    QLabel,
    QWidget,
)
from PySide6.QtGui import QFont, QColor, QIcon
from PySide6.QtCore import Qt

try:
    import spec_kit
    SPEC_KIT_AVAILABLE = True
except ImportError:
    SPEC_KIT_AVAILABLE = False


class SpecKitTheme:
    """Spec Kit-inspired theme for Magic Viewer"""

    # Color Palette
    COLORS = {
        "primary": "#0e639c",
        "primary_hover": "#1177bb",
        "primary_active": "#0a4a7f",
        "background": "#1e1e1e",
        "surface": "#2d2d2d",
        "border": "#3c3c3c",
        "text": "#e0e0e0",
        "text_secondary": "#999999",
        "success": "#4ec9b0",
        "warning": "#ce9178",
        "error": "#f48771",
        "accent": "#569cd6",
    }

    # Typography
    FONTS = {
        "display": ("Arial", 24, QFont.Bold),
        "heading": ("Arial", 18, QFont.Bold),
        "subheading": ("Arial", 14, QFont.Bold),
        "body": ("Arial", 11, QFont.Normal),
        "small": ("Arial", 9, QFont.Normal),
    }

    @staticmethod
    def get_stylesheet():
        """Get complete Spec Kit-inspired stylesheet"""
        return """
        /* Main Window */
        QMainWindow {
            background-color: #1e1e1e;
            color: #e0e0e0;
        }

        QWidget {
            background-color: #1e1e1e;
            color: #e0e0e0;
        }

        /* Groups and Frames */
        QGroupBox {
            border: 1px solid #3c3c3c;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
            color: #ffffff;
            font-weight: bold;
            font-size: 12px;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }

        /* Buttons */
        QPushButton {
            background-color: #0e639c;
            color: #ffffff;
            border: none;
            padding: 10px 16px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 11px;
            min-height: 36px;
        }

        QPushButton:hover {
            background-color: #1177bb;
        }

        QPushButton:pressed {
            background-color: #0a4a7f;
        }

        QPushButton:focus {
            outline: 2px solid #569cd6;
            outline-offset: 2px;
        }

        /* Combo Boxes */
        QComboBox {
            background-color: #2d2d2d;
            color: #e0e0e0;
            border: 1px solid #3c3c3c;
            border-radius: 4px;
            padding: 6px 8px;
            font-size: 11px;
            min-height: 32px;
        }

        QComboBox:hover {
            border: 1px solid #0e639c;
        }

        QComboBox::drop-down {
            border: none;
            width: 20px;
        }

        QComboBox::down-arrow {
            image: none;
        }

        /* Checkboxes */
        QCheckBox {
            color: #e0e0e0;
            spacing: 8px;
            font-size: 11px;
        }

        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border-radius: 3px;
            border: 1px solid #3c3c3c;
            background-color: #2d2d2d;
        }

        QCheckBox::indicator:hover {
            border: 1px solid #0e639c;
        }

        QCheckBox::indicator:checked {
            background-color: #0e639c;
            border: 1px solid #0e639c;
        }

        /* Labels */
        QLabel {
            color: #e0e0e0;
            font-size: 11px;
        }

        /* Scroll Bars */
        QScrollBar:vertical {
            width: 12px;
            background-color: #1e1e1e;
        }

        QScrollBar::handle:vertical {
            background-color: #3c3c3c;
            border-radius: 6px;
            min-height: 20px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #4c4c4c;
        }

        /* Splitter */
        QSplitter::handle:horizontal {
            width: 4px;
            background-color: #2d2d2d;
        }

        QSplitter::handle:horizontal:hover {
            background-color: #0e639c;
        }
        """

    @staticmethod
    def get_color(key):
        """Get color from theme"""
        return SpecKitTheme.COLORS.get(key, "#ffffff")

    @staticmethod
    def get_font(style="body"):
        """Get font from theme"""
        font_tuple = SpecKitTheme.FONTS.get(style, SpecKitTheme.FONTS["body"])
        font = QFont(font_tuple[0], font_tuple[1])
        if font_tuple[2] == QFont.Bold:
            font.setBold(True)
        return font


class SpecKitButton(QPushButton):
    """Spec Kit-styled button component"""

    def __init__(self, text, variant="primary"):
        super().__init__(text)
        self.variant = variant
        self.setMinimumHeight(36)
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(SpecKitTheme.get_font("small"))


class SpecKitLabel(QLabel):
    """Spec Kit-styled label component"""

    def __init__(self, text, style="body"):
        super().__init__(text)
        self.setFont(SpecKitTheme.get_font(style))


class SpecKitCard(QWidget):
    """Spec Kit-styled card component"""

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QVBoxLayout

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(12, 12, 12, 12)
        self.layout.setSpacing(8)

        if title:
            title_label = SpecKitLabel(title, "subheading")
            self.layout.addWidget(title_label)

        self.setLayout(self.layout)
        self.setStyleSheet(
            f"""
            QWidget {{
                background-color: #2d2d2d;
                border: 1px solid #3c3c3c;
                border-radius: 8px;
                padding: 12px;
            }}
            """
        )

    def add_widget(self, widget):
        """Add widget to card"""
        self.layout.addWidget(widget)
