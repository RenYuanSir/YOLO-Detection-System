from yolo_detection_system.ultralytics import YOLO
from yolo_detection_system.config import Config


class ObjectDetector:
    def __init__(self):
        self.model = YOLO(Config.MODEL_PATH)
        self.status = "idle"  # idle/processing
        self.frame_queue = []

        # 检查模型是否加载成功
        if not hasattr(self.model, 'names'):
            raise ValueError("加载的模型不包含类别名称信息")

    def detect(self, frame):
        """执行目标检测"""
        self.status = "processing"
        try:
            results = self.model.track(frame, persist=True, verbose=False)[0]
            return results
        except Exception as e:
            raise RuntimeError(f"检测失败: {str(e)}")
        finally:
            self.status = "idle"

    def add_frame_to_queue(self, frame):
        """添加帧到处理队列"""
        if len(self.frame_queue) < 5:  # 限制队列长度
            self.frame_queue.append(frame)

    def process_queue(self):
        """处理队列中的帧"""
        if self.frame_queue and self.status == "idle":
            frame = self.frame_queue.pop(0)
            return self.detect(frame)
        return None
