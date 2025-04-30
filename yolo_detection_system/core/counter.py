from yolo_detection_system.ultralytics.solutions import object_counter



class ObjectCounter:
    def __init__(self, class_names):
        region_points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.class_names = class_names  # 保存类别名称
        self.counter = object_counter.ObjectCounter(
            view_img=False,
            reg_pts=region_points,
            classes_names=self.class_names,  # 使用保存的类别名称
            draw_tracks=True,
            line_thickness=2
        )
        self.tracked_objects = {}
        self.max_frames_missing = 30

    def update(self, results):
        """更新计数器"""
        if not results.boxes:
            return None

        boxes = results.boxes.xyxy.cpu().numpy()
        clss = results.boxes.cls.cpu().numpy()
        track_ids = results.boxes.id.cpu().numpy() if results.boxes.id is not None else None

        if track_ids is None:
            return self._simple_count(boxes, clss)
        return self._track_count(boxes, clss, track_ids)

    def _track_count(self, boxes, clss, track_ids):
        """使用跟踪ID进行计数"""
        counts = {}

        for box, cls, track_id in zip(boxes, clss, track_ids):
            cls = int(cls)
            track_id = int(track_id)
            cls_name = self.class_names[cls]  # 使用保存的类别名称

            if cls_name not in counts:
                counts[cls_name] = 0

            if cls_name not in self.counter.classwise_counts:
                self.counter.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}

            if track_id not in self.tracked_objects:
                self.tracked_objects[track_id] = {
                    'cls': cls_name,
                    'counted': False,
                    'positions': []
                }
                counts[cls_name] += 1
                self.counter.classwise_counts[cls_name]["IN"] += 1
                self.tracked_objects[track_id]['counted'] = True

            centroid = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
            self.tracked_objects[track_id]['positions'].append(centroid)

        self._cleanup_tracked_objects()
        return counts

    def _simple_count(self, boxes, clss):
        """简单计数方法"""
        counts = {}
        for box, cls in zip(boxes, clss):
            cls = int(cls)
            cls_name = self.class_names[cls]

            if cls_name not in counts:
                counts[cls_name] = 0
                if cls_name not in self.counter.classwise_counts:
                    self.counter.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}

            counts[cls_name] += 1
            self.counter.classwise_counts[cls_name]["IN"] += 1

        return counts

    def _cleanup_tracked_objects(self):
        """清理长时间未出现的跟踪对象"""
        to_delete = [
            tid for tid, obj in self.tracked_objects.items()
            if len(obj['positions']) > self.max_frames_missing
        ]
        for tid in to_delete:
            del self.tracked_objects[tid]

    def get_summary(self):
        """获取计数摘要"""
        return {
            cls: counts["IN"] + counts["OUT"]
            for cls, counts in self.counter.classwise_counts.items()
            if (counts["IN"] + counts["OUT"]) > 0
        }

    def reset(self):
        """完全重置计数器状态"""
        self.classwise_counts = {}
        self.tracked_objects = {}
        self.total_counts = {name: 0 for name in self.class_names}
