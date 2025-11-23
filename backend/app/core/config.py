from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """系統設定"""

    # 應用程式設定
    app_name: str = "Real-time Object Detection System"
    debug: bool = False

    # 視訊來源設定
    video_source: int | str = 0  # 0 = USB 攝影機, 或 RTSP URL

    # YOLOv8 模型設定
    model_path: str = "yolov8n.pt"  # yolov8n.pt, yolov8s.pt, yolov8m.pt
    confidence_threshold: float = 0.5
    iou_threshold: float = 0.45

    # 串流設定
    target_fps: int = 15
    jpeg_quality: int = 80
    frame_width: int = 640
    frame_height: int = 480

    # 中文字型設定
    font_path: str = "./static/fonts/NotoSansTC-Regular.ttf"
    font_size: int = 20

    # 資料庫設定
    db_path: str = "sqlite:///./detections.db"

    # CORS 設定
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"

settings = Settings()
