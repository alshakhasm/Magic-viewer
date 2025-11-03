"""Shared custom Qt widgets used across Magic Viewer."""

from __future__ import annotations

from PySide6.QtCore import QModelIndex, Qt, QTimer, QEvent
from PySide6.QtCore import QItemSelectionModel
from PySide6.QtWidgets import (
    QTreeWidget,
    QTableWidget,
    QAbstractItemView,
    QApplication,
    QWidget,
)


class ClearableTreeWidget(QTreeWidget):
    """
    QTreeWidget that clears selection when the user clicks empty space or the widget
    loses focus. Using a queued clear ensures Qt processes the click first, then the
    highlight is removed so it does not linger.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        app = QApplication.instance()
        if app:
            app.installEventFilter(self)

    def _clear_selection_now(self) -> None:
        """Remove all selection state immediately."""
        # Clear item selection flags.
        for item in self.selectedItems():
            item.setSelected(False)

        self.blockSignals(True)
        super().clearSelection()
        self.blockSignals(False)

        model = self.selectionModel()
        if model:
            model.clearSelection()
            model.setCurrentIndex(QModelIndex(), QItemSelectionModel.Clear)

        self.setCurrentItem(None)
        self.setCurrentIndex(QModelIndex())
        original_mode = self.selectionMode()
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.viewport().update()
        self.setSelectionMode(original_mode)
        self.clearFocus()

    def _clear_selection_queued(self) -> None:
        """Schedule selection clearing after Qt finishes processing the event."""
        QTimer.singleShot(0, self._clear_selection_now)

    def mousePressEvent(self, event):
        index = self.indexAt(event.pos())
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton and not index.isValid():
            self._clear_selection_queued()

    def focusOutEvent(self, event):
        self._clear_selection_now()
        super().focusOutEvent(event)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress:
            # Ignore clicks that originate from this widget, its viewport, or children.
            if isinstance(obj, QWidget) and (
                obj is self or obj is self.viewport() or self.isAncestorOf(obj)
            ):
                return super().eventFilter(obj, event)

            # If click happens outside the tree, clear selection.
            if self.selectedItems():
                # Determine if click target lies within our bounds; if not, clear.
                viewport = self.viewport()
                if event is not None and hasattr(event, "globalPosition"):
                    pos = event.globalPosition().toPoint()
                else:
                    pos = event.globalPos()
                local_pos = viewport.mapFromGlobal(pos)
                if not viewport.rect().contains(local_pos):
                    self._clear_selection_now()
        return super().eventFilter(obj, event)


class ClearableTableWidget(QTableWidget):
    """
    QTableWidget that clears selection when clicking outside or blank space,
    mirroring ClearableTreeWidget behaviour so list panels start deselected.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        app = QApplication.instance()
        if app:
            app.installEventFilter(self)

    def _clear_selection_now(self):
        self.blockSignals(True)
        super().clearSelection()
        self.blockSignals(False)
        self.viewport().update()
        self.clearFocus()

    def _clear_selection_queued(self):
        QTimer.singleShot(0, self._clear_selection_now)

    def mousePressEvent(self, event):
        index = self.indexAt(event.pos())
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton and not index.isValid():
            self._clear_selection_queued()

    def focusOutEvent(self, event):
        self._clear_selection_now()
        super().focusOutEvent(event)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress:
            if isinstance(obj, QWidget) and (
                obj is self or obj is self.viewport() or self.isAncestorOf(obj)
            ):
                return super().eventFilter(obj, event)

            if self.selectedItems():
                if event is not None and hasattr(event, "globalPosition"):
                    pos = event.globalPosition().toPoint()
                else:
                    pos = event.globalPos()
                local_pos = self.viewport().mapFromGlobal(pos)
                if not self.viewport().rect().contains(local_pos):
                    self._clear_selection_now()
        return super().eventFilter(obj, event)
