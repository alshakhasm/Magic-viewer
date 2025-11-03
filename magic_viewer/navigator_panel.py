"""NavigatorPanel - patient/study/series hierarchy sidebar."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTreeWidgetItem,
    QToolBar,
    QComboBox,
    QLineEdit,
)

from .navigator_model import HierarchyNode
from .widgets import ClearableTreeWidget


class NavigatorPanel(QWidget):
    series_activated = Signal(dict)
    node_removed = Signal(str)
    visibility_changed = Signal(str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._node_map = {}
        self._records = {}
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        toolbar = QToolBar()
        toolbar.setIconSize(QSize(16, 16))

        self.view_selector = QComboBox()
        self.view_selector.addItems(["Subject Hierarchy", "All Nodes"])
        toolbar.addWidget(self.view_selector)

        toolbar.addSeparator()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search...")
        toolbar.addWidget(self.search_box)

        toolbar.addSeparator()
        self.expand_action = QAction("Expand", self)
        toolbar.addAction(self.expand_action)
        self.collapse_action = QAction("Collapse", self)
        toolbar.addAction(self.collapse_action)

        layout.addWidget(toolbar)

        self.tree = ClearableTreeWidget()
        self.tree.setColumnCount(2)
        self.tree.setHeaderLabels(["Name", "Type"])
        self.tree.setExpandsOnDoubleClick(False)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        self.tree.itemChanged.connect(self._on_item_changed)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        layout.addWidget(self.tree, 1)

        self.expand_action.triggered.connect(self.tree.expandAll)
        self.collapse_action.triggered.connect(self.tree.collapseAll)

    def populate(self, root: HierarchyNode, record_lookup: dict[str, dict]):
        self.tree.clear()
        self._node_map = {}
        self._records = record_lookup

        self.tree.blockSignals(True)

        def add_items(parent_item, node: HierarchyNode):
            item = QTreeWidgetItem(parent_item)
            item.setText(0, node.name)
            item.setText(1, node.node_type.title())
            item.setData(0, Qt.UserRole, node.node_id)
            item.setData(0, Qt.UserRole + 1, node.node_type)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable | Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            item.setCheckState(0, Qt.Checked if node.visible else Qt.Unchecked)
            self._node_map[node.node_id] = item
            for child in node.children:
                add_items(item, child)

        for child in root.children:
            add_items(self.tree.invisibleRootItem(), child)

        self.tree.blockSignals(False)
        self.tree.expandToDepth(1)

    def _on_item_double_clicked(self, item: QTreeWidgetItem, column: int):
        node_id = item.data(0, Qt.UserRole)
        record = self._records.get(node_id)
        if record:
            self.series_activated.emit(record)

    def _on_item_changed(self, item: QTreeWidgetItem, column: int):
        if column != 0:
            return
        node_id = item.data(0, Qt.UserRole)
        if not node_id:
            return
        node_type = item.data(0, Qt.UserRole + 1)
        visible = item.checkState(0) == Qt.Checked
        self.visibility_changed.emit(node_id, visible)
        record = self._records.get(node_id)
        if record is not None:
            record['visible'] = visible
            if visible and node_type == 'series':
                self.series_activated.emit(record)
