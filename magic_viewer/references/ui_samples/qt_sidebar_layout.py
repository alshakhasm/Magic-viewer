# Qt Sidebar Layout Pattern
# SOURCE: PySide6 Documentation + Qt Examples
# PURPOSE: Reference implementation of sidebar layout
# ADAPTED FOR: Magic Viewer sidebar design

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QGroupBox, QComboBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class QtSidebarLayoutExample:
    """
    Reference implementation of Qt sidebar layout.
    Study this pattern to understand sidebar construction.
    """
    
    @staticmethod
    def basic_sidebar_structure():
        """
        Basic sidebar structure:
        - Fixed width left panel
        - Flexible main area
        - Vertical scrolling in sidebar
        """
        
        class SidebarWidget(QWidget):
            def __init__(self):
                super().__init__()
                
                # Main horizontal layout
                main_layout = QHBoxLayout()
                
                # SIDEBAR (fixed width)
                sidebar_layout = QVBoxLayout()
                sidebar_layout.setContentsMargins(12, 12, 12, 12)
                sidebar_layout.setSpacing(12)
                
                # Title
                title = QLabel("Sidebar")
                title.setFont(QFont("Arial", 16, QFont.Bold))
                sidebar_layout.addWidget(title)
                
                # Group 1
                group1 = QGroupBox("Group 1")
                group1_layout = QVBoxLayout()
                group1_layout.addWidget(QPushButton("Button 1"))
                group1_layout.addWidget(QPushButton("Button 2"))
                group1.setLayout(group1_layout)
                sidebar_layout.addWidget(group1)
                
                # Group 2
                group2 = QGroupBox("Group 2")
                group2_layout = QVBoxLayout()
                group2_layout.addWidget(QLabel("Option:"))
                group2_layout.addWidget(QComboBox())
                group2.setLayout(group2_layout)
                sidebar_layout.addWidget(group2)
                
                # Spacer (push items to top)
                sidebar_layout.addStretch()
                
                sidebar_widget = QWidget()
                sidebar_widget.setLayout(sidebar_layout)
                sidebar_widget.setMaximumWidth(280)
                
                # MAIN AREA (flexible)
                main_layout.addWidget(sidebar_widget, 1)
                main_layout.addWidget(QLabel("Main Area"), 3)
                
                self.setLayout(main_layout)
        
        return SidebarWidget()
    
    @staticmethod
    def groupbox_pattern():
        """GroupBox organization pattern"""
        
        class GroupedSidebar(QWidget):
            def __init__(self):
                super().__init__()
                
                layout = QVBoxLayout()
                layout.setContentsMargins(12, 12, 12, 12)
                layout.setSpacing(12)
                
                # PATTERN: Each group is independent
                
                # FILE OPERATIONS GROUP
                file_group = QGroupBox("File Operations")
                file_layout = QVBoxLayout()
                file_layout.addWidget(QPushButton("📁 Load"))
                file_layout.addWidget(QPushButton("💾 Save"))
                file_group.setLayout(file_layout)
                layout.addWidget(file_group)
                
                # SETTINGS GROUP
                settings_group = QGroupBox("Settings")
                settings_layout = QVBoxLayout()
                settings_layout.addWidget(QLabel("Preset:"))
                settings_layout.addWidget(QComboBox())
                settings_group.setLayout(settings_layout)
                layout.addWidget(settings_group)
                
                # TOOLS GROUP
                tools_group = QGroupBox("Tools")
                tools_layout = QVBoxLayout()
                tools_layout.addWidget(QPushButton("🔧 Tool 1"))
                tools_layout.addWidget(QPushButton("🔧 Tool 2"))
                tools_group.setLayout(tools_layout)
                layout.addWidget(tools_group)
                
                layout.addStretch()
                self.setLayout(layout)
        
        return GroupedSidebar()
    
    @staticmethod
    def layout_tips():
        """
        Layout tips and best practices
        """
        tips = """
SIDEBAR LAYOUT TIPS:

1. STRUCTURE
   - Fixed width (usually 250-300px)
   - Vertical scroll capability
   - Grouped sections
   - Spacer at bottom (addStretch())

2. SPACING
   - Margins: 12px top/bottom/left/right
   - Spacing between items: 8-12px
   - Consistent padding

3. GROUPING
   - Use QGroupBox for sections
   - One feature per group
   - Clear titles
   - Logical ordering

4. SIZING
   - Set sidebar maximum width: setMaximumWidth(280)
   - Main area expands: addStretch()
   - Buttons min height: 36px

5. STYLING
   - Consistent fonts
   - Color scheme
   - Hover effects
   - Active states

6. RESPONSIVENESS
   - Sidebar doesn't resize
   - Main area expands
   - Content reflows within constraints
   - Test on different window sizes

TYPICAL SIDEBAR GROUPS:
- File operations (load, save, close)
- View/presets (dropdown, buttons)
- Tools (actions, toggles)
- Settings (configuration)
- Navigation (tabs, sidebar items)

PERFORMANCE:
- Use layouts efficiently
- Don't create excessive widgets
- Lazy load if needed
- Cache frequently accessed items
        """
        return tips


# EXAMPLE IMPLEMENTATION FOR MAGIC VIEWER:
"""
Based on this reference, here's how to implement in Magic Viewer:

1. Import pattern from reference
2. Create organized groups (file ops, presets, tools, library)
3. Set fixed sidebar width (280px)
4. Flexible main viewer area
5. Add spacing and margins consistently
6. Apply dark theme styling

See: magic_viewer/ui_layout.py for actual implementation
"""


# LEARNING CHECKLIST:
"""
After studying this reference, you should understand:

✓ QVBoxLayout vs QHBoxLayout
✓ setContentsMargins() and setSpacing()
✓ QGroupBox for organizing sections
✓ addStretch() for flexible spacing
✓ setMaximumWidth() for constraints
✓ Widget hierarchy and nesting
✓ Layout management patterns
"""
