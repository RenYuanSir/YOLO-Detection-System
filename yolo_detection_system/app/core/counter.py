from typing import Dict, Optional, Any
import numpy as np


class ObjectCounter:
    def __init__(self, class_names: Dict[int, str]):
        self.class_names = class_names
        self.classwise_counts: Dict[str, Dict[str, int]] = {}
        self.tracked_objects: Dict[int, dict] = {}
        self.max_frames_missing = 30

    def update(self, results: Any) -> Optional[Dict[str, int]]:
        if not results.boxes:
            self._increment_missing_frames()
            return None

        boxes = results.boxes.xyxy.cpu().numpy()
        clss = results.boxes.cls.cpu().numpy()
        track_ids = (
            results.boxes.id.cpu().numpy()
            if results.boxes.id is not None
            else None
        )

        self._increment_missing_frames()

        if track_ids is None:
            return self._simple_count(boxes, clss)
        return self._track_count(boxes, clss, track_ids)

    def _track_count(self, boxes: np.ndarray, clss: np.ndarray, track_ids: np.ndarray) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for box, cls, track_id in zip(boxes, clss, track_ids):
            cls = int(cls)
            track_id = int(track_id)
            cls_name = self.class_names.get(cls, f"class_{cls}")

            if cls_name not in counts:
                counts[cls_name] = 0
            if cls_name not in self.classwise_counts:
                self.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}

            if track_id not in self.tracked_objects:
                self.tracked_objects[track_id] = {
                    "cls": cls_name,
                    "counted": False,
                    "positions": [],
                    "missing_frames": 0,
                }
                counts[cls_name] += 1
                self.classwise_counts[cls_name]["IN"] += 1
                self.tracked_objects[track_id]["counted"] = True
            else:
                self.tracked_objects[track_id]["missing_frames"] = 0

            centroid = ((float(box[0]) + float(box[2])) / 2, (float(box[1]) + float(box[3])) / 2)
            self.tracked_objects[track_id]["positions"].append(centroid)

        self._cleanup_tracked_objects()
        return counts

    def _simple_count(self, boxes: np.ndarray, clss: np.ndarray) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for _, cls in zip(boxes, clss):
            cls = int(cls)
            cls_name = self.class_names.get(cls, f"class_{cls}")
            if cls_name not in counts:
                counts[cls_name] = 0
            if cls_name not in self.classwise_counts:
                self.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}
            counts[cls_name] += 1
            self.classwise_counts[cls_name]["IN"] += 1
        return counts

    def _increment_missing_frames(self) -> None:
        for obj in self.tracked_objects.values():
            obj["missing_frames"] += 1

    def _cleanup_tracked_objects(self) -> None:
        to_delete = [
            tid for tid, obj in self.tracked_objects.items()
            if obj["missing_frames"] >= self.max_frames_missing
        ]
        for tid in to_delete:
            del self.tracked_objects[tid]

    def get_summary(self) -> Dict[str, int]:
        return {
            cls: counts["IN"] + counts["OUT"]
            for cls, counts in self.classwise_counts.items()
            if (counts["IN"] + counts["OUT"]) > 0
        }

    def reset(self) -> None:
        self.classwise_counts = {}
        self.tracked_objects = {}
