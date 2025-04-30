import json
from datetime import datetime
from pathlib import Path
from yolo_detection_system.config import Config


class DataLogger:
    def __init__(self, log_dir=str(Config.LOG_DIR)):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

    def log_final_results(self, results):
        """
        记录最终结果到当日文件
        :param results: 包含timestamp、counts和total的字典
        :return: 文件路径
        """
        try:
            # 创建以日期命名的文件
            today = datetime.now().strftime("%Y-%m-%d")
            log_file = self.log_dir / f"{today}.json"

            # 读取现有数据或初始化
            data = []
            if log_file.exists():
                with open(log_file, 'r') as f:
                    data = json.load(f)

            # 追加新记录
            data.append(results)

            # 写回文件
            with open(log_file, 'w') as f:
                json.dump(data, f, indent=2)

            return str(log_file)

        except Exception as e:
            print(f"记录最终结果失败: {e}")
            return "记录失败"
