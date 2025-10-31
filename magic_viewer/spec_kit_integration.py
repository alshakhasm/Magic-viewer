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

    # Color Palette - Green Terminal Style with Golden Accents
    COLORS = {
        "primary": "#00d084",
        "primary_hover": "#00ff9a",
        "primary_active": "#00a860",
        "background": "#1a1a1a",
        "surface": "#242424",
        "border": "#2d2d2d",
        "text": "#00d084",
        "text_secondary": "#00a860",
        "success": "#00ff9a",
        "warning": "#d4af37",
        "error": "#ff6b6b",
        "accent": "#d4af37",
        "gold": "#d4af37",
    }

    # Typography - Monospace fonts
    FONTS = {
        "display": ("Menlo", 24, QFont.Bold),
        "heading": ("Menlo", 18, QFont.Bold),
        "subheading": ("Menlo", 14, QFont.Bold),
        "body": ("Menlo", 11, QFont.Normal),
        "small": ("Menlo", 9, QFont.Normal),
    }

    @staticmethod
    def get_stylesheet():
        """Get complete Spec Kit-inspired stylesheet with green terminal theme"""
        return """
        /* Main Window */
        QMainWindow {
            background-color: #1a1a1a;
            color: #00d084;
        }

        QWidget {
            background-color: #1a1a1a;
            color: #00d084;
        }

        /* QGroupBox */
        QGroupBox {
            border: 1px solid #d4af37;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
            color: #d4af37;
            font-weight: bold;
            font-size: 12px;
            font-family: Menlo;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }

        /* Buttons */
        QPushButton {
            background-color: #00a860;
            color: #1a1a1a;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            font-weight: 600;
            font-size: 10px;
            min-height: 28px;
            font-family: Menlo;
        }

        QPushButton:hover {
            background-color: #00ff9a;
            color: #1a1a1a;
        }

        QPushButton:pressed {
            background-color: #00815a;
        }

        QPushButton:focus {
            outline: 2px solid #d4af37;
            outline-offset: 2px;
        }

        /* Combo Boxes */
        QComboBox {
            background-color: #242424;
            color: #00d084;
            border: 1px solid #2d2d2d;
            border-radius: 4px;
            padding: 6px 8px;
            font-size: 11px;
            min-height: 32px;
            font-family: Menlo;
        }

        QComboBox:hover {
            border: 1px solid #d4af37;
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
            color: #00d084;
            spacing: 8px;
            font-size: 11px;
            font-family: Menlo;
        }

        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border-radius: 3px;
            border: 1px solid #2d2d2d;
            background-color: #242424;
        }

        QCheckBox::indicator:hover {
            border: 1px solid #d4af37;
        }

        QCheckBox::indicator:checked {
            background-color: #d4af37;
            border: 1px solid #d4af37;
        }

        /* Labels */
        QLabel {
            color: #00d084;
            font-size: 11px;
            font-family: Menlo;
        }

        /* Scroll Bars */
        QScrollBar:vertical {
            width: 12px;
            background-color: #1a1a1a;
        }

        QScrollBar::handle:vertical {
            background-color: #00a860;
            border-radius: 6px;
            min-height: 20px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #d4af37;
        }

        /* Splitter */
        QSplitter::handle:horizontal {
            width: 4px;
            background-color: #2d2d2d;
        }

        QSplitter::handle:horizontal:hover {
            background-color: #d4af37;
        }

        /* Menu Bar */
        QMenuBar {
            background-color: #1a1a1a;
            color: #00d084;
            border-bottom: 1px solid #2d2d2d;
        }

        QMenuBar::item:selected {
            background-color: #d4af37;
            color: #1a1a1a;
        }

        /* Menus */
        QMenu {
            background-color: #242424;
            color: #00d084;
            border: 1px solid #2d2d2d;
        }

        QMenu::item:selected {
            background-color: #d4af37;
            color: #1a1a1a;
        }

        /* Status Bar */
        QStatusBar {
            background-color: #1a1a1a;
            color: #00d084;
            border-top: 1px solid #2d2d2d;
        }

        /* Progress Bar */
        QProgressBar {
            border: 1px solid #2d2d2d;
            border-radius: 4px;
            background-color: #242424;
            color: #00d084;
        }

        QProgressBar::chunk {
            background-color: #d4af37;
        }

        /* Line Edit */
        QLineEdit {
            background-color: #242424;
            color: #00d084;
            border: 1px solid #2d2d2d;
            border-radius: 4px;
            padding: 4px;
            font-family: Menlo;
        }

        QLineEdit:focus {
            border: 1px solid #d4af37;
        }

        /* Spinbox */
        QSpinBox, QDoubleSpinBox {
            background-color: #242424;
            color: #00d084;
            border: 1px solid #2d2d2d;
            border-radius: 4px;
            padding: 4px;
            font-family: Menlo;
        }

        QSpinBox:focus, QDoubleSpinBox:focus {
            border: 1px solid #d4af37;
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
        self.layout.setContentsMargins(6, 6, 6, 6)
        self.layout.setSpacing(4)

        if title:
            title_label = SpecKitLabel(title, "subheading")
            self.layout.addWidget(title_label)

        self.setLayout(self.layout)
        self.setStyleSheet(
            f"""
            QWidget {{
                background-color: #242424;
                border: 1px solid #2d2d2d;
                border-radius: 6px;
                padding: 6px;
            }}
            """
        )

    def add_widget(self, widget):
        """Add widget to card"""
        self.layout.addWidget(widget)
