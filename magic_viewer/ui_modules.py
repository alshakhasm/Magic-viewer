"""Module registry for Magic Viewer sidebar modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict

from PySide6.QtWidgets import QWidget

from .navigator_module import NavigatorModule


@dataclass
class ModuleEntry:
    name: str
    description: str
    factory: Callable[[], QWidget]


class ModuleRegistry:
    """Registry of modules available in the Navigator sidebar."""

    def __init__(self):
        self._entries: Dict[str, ModuleEntry] = {}

    def register(self, key: str, entry: ModuleEntry) -> None:
        self._entries[key] = entry

    def create_widget(self, key: str) -> QWidget:
        entry = self._entries[key]
        return entry.factory()

    def entries(self):
        return self._entries.items()


def build_default_registry() -> ModuleRegistry:
    registry = ModuleRegistry()
    registry.register(
        "navigator",
        ModuleEntry(
            name="Navigator",
            description="Subject hierarchy explorer",
            factory=lambda: NavigatorModule().widget(),
        ),
    )
    return registry
