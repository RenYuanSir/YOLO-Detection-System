import cv2


class VideoProcessor:
    def __init__(self):
        self.cap = None
        self.file_path = ""

    def open(self, file_path):
        """打开视频文件"""
        self.file_path = file_path
        self.cap = cv2.VideoCapture(file_path)

        if not self.cap.isOpened():
            raise RuntimeError(f"无法打开视频文件: {file_path}")

        return self.cap.get(cv2.CAP_PROP_FPS)

    def read_frame(self):
        """读取下一帧"""
        if not self.is_open():
            return None

        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def reset(self):
        """重置视频到开头"""
        if self.is_open():
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    def is_open(self):
        """检查视频是否已打开"""
        return self.cap is not None and self.cap.isOpened()

    def close(self):
        """关闭视频文件"""
        if self.cap:
            self.cap.release()
        self.cap = None
        self.file_path = ""
