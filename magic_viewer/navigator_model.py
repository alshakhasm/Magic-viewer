"""Navigator data model helpers"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class HierarchyNode:
    node_id: str
    name: str
    node_type: str
    metadata: Dict[str, str] = field(default_factory=dict)
    children: List["HierarchyNode"] = field(default_factory=list)
    parent_id: Optional[str] = None
    visible: bool = True

    def add_child(self, child: "HierarchyNode") -> None:
        child.parent_id = self.node_id
        self.children.append(child)

    def to_dict(self) -> Dict[str, any]:
        return {
            "id": self.node_id,
            "name": self.name,
            "type": self.node_type,
            "metadata": self.metadata,
            "visible": self.visible,
            "children": [child.to_dict() for child in self.children],
        }


def build_subject_hierarchy(records: Dict[str, Dict]) -> HierarchyNode:
    scene = HierarchyNode("scene", "Scene", "scene")

    patients: Dict[str, HierarchyNode] = {}
    studies: Dict[str, HierarchyNode] = {}

    for series_id, record in records.items():
        patient_name = record.get("PatientName", "Unknown Patient")
        study_uid = record.get("StudyInstanceUID", "UnknownStudy")
        series_uid = record.get("SeriesInstanceUID", series_id)

        if patient_name not in patients:
            patient_node = HierarchyNode(
                f"patient::{patient_name}",
                patient_name,
                "patient",
                metadata={
                    "PatientID": record.get("PatientID", "N/A"),
                    "BirthDate": record.get("BirthDate", "")
                }
            )
            scene.add_child(patient_node)
            patients[patient_name] = patient_node
        patient_node = patients[patient_name]

        study_key = f"{patient_node.node_id}::{study_uid}"
        if study_key not in studies:
            study_node = HierarchyNode(
                study_key,
                record.get("StudyDescription", "Study"),
                "study",
                metadata={
                    "StudyDate": record.get("StudyDate", ""),
                    "StudyID": record.get("StudyID", "")
                }
            )
            patient_node.add_child(study_node)
            studies[study_key] = study_node
        study_node = studies[study_key]

        series_node = HierarchyNode(
            series_uid,
            record.get("SeriesDescription", "Series"),
            "series",
            metadata={
                "Modality": record.get("Modality", ""),
                "NumSlices": str(record.get("NumSlices", 0)),
                "AddedOn": record.get("AddedOn", ""),
                "path": record.get("path", ""),
            },
            visible=record.get("visible", False),
        )
        study_node.add_child(series_node)

    return scene


def flatten_hierarchy(root: HierarchyNode) -> Dict[str, HierarchyNode]:
    mapping = {root.node_id: root}
    queue = list(root.children)
    while queue:
        node = queue.pop(0)
        mapping[node.node_id] = node
        queue.extend(node.children)
    return mapping


__all__ = [
    "HierarchyNode",
    "build_subject_hierarchy",
    "flatten_hierarchy",
]
