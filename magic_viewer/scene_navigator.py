"""
Scene Hierarchy Navigator - Similar to 3D Slicer
Displays and manages scene nodes (volumes, segmentations, transforms)
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTreeWidgetItem,
    QPushButton, QHeaderView, QAbstractItemView, QMenu, QMessageBox
)
from PySide6.QtCore import Qt, Signal

from magic_viewer.spec_kit_integration import SpecKitTheme, SpecKitButton
from magic_viewer.widgets import ClearableTreeWidget


class SceneNavigator(QWidget):
    """Scene hierarchy navigator widget"""
    
    node_selected = Signal(str)  # Emits node ID
    node_visibility_changed = Signal(str, bool)  # Emits node ID, visibility
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.nodes = {}
        self.init_ui()
    
    def init_ui(self):
        """Initialize the scene navigator UI"""
        layout = QVBoxLayout()
        layout.setSpacing(6)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Scene tree
        self.tree = ClearableTreeWidget()
        self.tree.setHeaderLabels(["Node", "Type", "Visibility"])
        self.tree.setColumnCount(3)
        self.tree.setMaximumHeight(250)
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.itemClicked.connect(self.on_item_clicked)
        self.tree.customContextMenuRequested.connect(self.on_context_menu)
        
        self.tree.setStyleSheet(f"""
            QTreeWidget {{
                background-color: {SpecKitTheme.get_color("background")};
                color: {SpecKitTheme.get_color("text")};
                border: 1px solid {SpecKitTheme.get_color("border")};
                border-radius: 4px;
                padding: 2px;
            }}
            QTreeWidget::item {{
                padding: 4px;
                height: 22px;
            }}
            QTreeWidget::item:hover {{
                background-color: {SpecKitTheme.get_color("surface")};
            }}
            QTreeWidget::item:selected {{
                background-color: {SpecKitTheme.get_color("primary")};
                color: white;
            }}
        """)
        
        layout.addWidget(self.tree)
        
        # Control buttons
        control_layout = QHBoxLayout()
        control_layout.setSpacing(3)
        
        add_btn = SpecKitButton("+ Add")
        add_btn.setMaximumHeight(24)
        add_btn.clicked.connect(self.on_add_node)
        control_layout.addWidget(add_btn)
        
        delete_btn = SpecKitButton("- Delete")
        delete_btn.setMaximumHeight(24)
        delete_btn.clicked.connect(self.on_delete_node)
        control_layout.addWidget(delete_btn)
        
        control_layout.addStretch()
        layout.addLayout(control_layout)
        
        self.setLayout(layout)
        
        # Add sample scene
        self.add_sample_scene()
    
    def add_sample_scene(self):
        """Add sample scene hierarchy"""
        # Root: Scene
        scene_item = QTreeWidgetItem()
        scene_item.setText(0, "Scene")
        scene_item.setData(0, Qt.UserRole, "scene")
        self.tree.addTopLevelItem(scene_item)
        
        # Volume node
        volume_item = QTreeWidgetItem(scene_item)
        volume_item.setText(0, "CT Volume")
        volume_item.setText(1, "Volume")
        volume_item.setText(2, "Visible")
        volume_item.setData(0, Qt.UserRole, "volume_1")
        
        # Segmentation node
        seg_item = QTreeWidgetItem(scene_item)
        seg_item.setText(0, "Segmentation")
        seg_item.setData(0, Qt.UserRole, "segmentation_1")
        self.tree.expandItem(scene_item)
        
        # Segmentation children
        seg_children = [
            ("Bone Segment", "bone_seg"),
            ("Tissue Segment", "tissue_seg"),
        ]
        
        for name, id in seg_children:
            child = QTreeWidgetItem(seg_item)
            child.setText(0, name)
            child.setText(1, "Segment")
            child.setText(2, "✓")
            child.setData(0, Qt.UserRole, id)
        
        self.tree.expandItem(seg_item)
        
        # Transform node
        transform_item = QTreeWidgetItem(scene_item)
        transform_item.setText(0, "Transform")
        transform_item.setText(1, "Transform")
        transform_item.setData(0, Qt.UserRole, "transform_1")
        
        # Adjust column widths
        self.tree.resizeColumnToContents(0)
        self.tree.resizeColumnToContents(1)
        self.tree.resizeColumnToContents(2)
    
    def on_item_clicked(self, item, column):
        """Handle item click"""
        node_id = item.data(0, Qt.UserRole)
        if column == 2:  # Visibility column
            current = item.text(2)
            new_visibility = "Hidden" if current == "Visible" else "Visible"
            item.setText(2, new_visibility)
            self.node_visibility_changed.emit(node_id, "Visible" in new_visibility)
            print(f"Node {node_id} visibility: {new_visibility}")
        else:
            self.node_selected.emit(node_id)
            print(f"Selected node: {node_id}")
    
    def on_add_node(self):
        """Add new node"""
        print("Adding new node...")
        # Create new volume node
        current_item = self.tree.currentItem()
        if not current_item:
            current_item = self.tree.topLevelItem(0)
        
        new_item = QTreeWidgetItem(current_item)
        new_item.setText(0, "📦 New Volume")
        new_item.setText(1, "Volume")
        new_item.setText(2, "👁️ Visible")
        new_item.setData(0, Qt.UserRole, f"volume_{len(self.nodes)}")
        
        if current_item.childCount() == 1:
            self.tree.expandItem(current_item)
    
    def on_delete_node(self):
        """Delete selected node"""
        current_item = self.tree.currentItem()
        if current_item and current_item.parent():
            print(f"🗑️ Deleting node: {current_item.text(0)}")
            current_item.parent().removeChild(current_item)
    
    def on_context_menu(self, position):
        """Show context menu"""
        item = self.tree.itemAt(position)
        if not item:
            return
        
        menu = QMenu()
        
        # Add options based on node type
        node_type = item.text(1)
        
        if "Volume" in node_type:
            menu.addAction("Edit Transfer Function")
            menu.addAction("Show Statistics")
            menu.addSeparator()
        
        if "Segment" in node_type:
            menu.addAction("Edit Segment")
            menu.addAction("Measure")
            menu.addSeparator()
        
        menu.addAction("Rename", lambda: self.rename_node(item))
        menu.addAction("Delete", self.on_delete_node)
        
        menu.exec(self.tree.mapToGlobal(position))
    
    def rename_node(self, item):
        """Rename node"""
        print(f"Renaming: {item.text(0)}")
    
    def add_volume(self, name, volume_id):
        """Add a volume to the scene"""
        root = self.tree.topLevelItem(0)
        item = QTreeWidgetItem(root)
        item.setText(0, f"{name}")
        item.setText(1, "Volume")
        item.setText(2, "Visible")
        item.setData(0, Qt.UserRole, volume_id)
        self.nodes[volume_id] = item
        print(f"Added volume: {name}")
    
    def add_segmentation(self, name, seg_id, parent_volume_id=None):
        """Add a segmentation to the scene"""
        parent = self.tree.topLevelItem(0)
        
        # Find or create segmentation parent
        seg_parent = None
        for i in range(parent.childCount()):
            child = parent.child(i)
            if "Segmentation" in child.text(0):
                seg_parent = child
                break
        
        if not seg_parent:
            seg_parent = QTreeWidgetItem(parent)
            seg_parent.setText(0, "Segmentation")
            seg_parent.setData(0, Qt.UserRole, "segmentation_group")
        
        item = QTreeWidgetItem(seg_parent)
        item.setText(0, f"{name}")
        item.setText(1, "Segment")
        item.setText(2, "Visible")
        item.setData(0, Qt.UserRole, seg_id)
        self.nodes[seg_id] = item
        print(f"Added segmentation: {name}")
    
    def remove_node(self, node_id):
        """Remove a node from the scene"""
        if node_id in self.nodes:
            item = self.nodes[node_id]
            parent = item.parent()
            if parent:
                parent.removeChild(item)
            del self.nodes[node_id]
            print(f"Removed node: {node_id}")
    
    def get_selected_node(self):
        """Get currently selected node"""
        item = self.tree.currentItem()
        if item:
            return item.data(0, Qt.UserRole)
        return None
