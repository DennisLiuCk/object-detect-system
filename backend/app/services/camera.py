import cv2
import numpy as np
from typing import Optional
import time

from app.core.config import settings


class CameraService:
    """攝影機/視訊源服務"""

    def __init__(self, source: Optional[int | str] = None):
        self.source = source if source is not None else settings.video_source
        self.cap = None
        self.is_running = False
        self.fps = 0
        self.frame_count = 0
        self.start_time = None

    def start(self) -> bool:
        """啟動視訊源"""
        try:
            self.cap = cv2.VideoCapture(self.source)

            # 設定解析度
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, settings.frame_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.frame_height)

            # 設定 FPS（如果支援）
            self.cap.set(cv2.CAP_PROP_FPS, settings.target_fps)

            if not self.cap.isOpened():
                print(f"✗ 無法開啟視訊源: {self.source}")
                return False

            self.is_running = True
            self.start_time = time.time()
            print(f"✓ 視訊源已啟動: {self.source}")
            return True

        except Exception as e:
            print(f"✗ 啟動視訊源時發生錯誤: {e}")
            return False

    def read_frame(self) -> Optional[np.ndarray]:
        """讀取一幀影像"""
        if not self.is_running or self.cap is None:
            return None

        ret, frame = self.cap.read()

        if not ret:
            print("⚠ 無法讀取影像幀")
            return None

        # 更新 FPS 計算
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        if elapsed_time > 0:
            self.fps = self.frame_count / elapsed_time

        return frame

    def stop(self):
        """停止視訊源"""
        self.is_running = False
        if self.cap is not None:
            self.cap.release()
            print("✓ 視訊源已停止")

    def get_fps(self) -> float:
        """取得當前 FPS"""
        return round(self.fps, 2)

    def restart(self, new_source: Optional[int | str] = None):
        """重新啟動視訊源"""
        self.stop()
        if new_source is not None:
            self.source = new_source
        time.sleep(0.5)  # 等待釋放資源
        return self.start()
