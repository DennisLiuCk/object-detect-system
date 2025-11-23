"""測試 Settings 配置"""
import pytest
from app.core.config import Settings


@pytest.mark.unit
class TestSettings:
    """Settings 單元測試"""

    def test_default_settings(self):
        """測試預設設定值"""
        settings = Settings()

        assert settings.app_name == "Real-time Object Detection System"
        assert settings.debug is False
        assert settings.video_source == 0
        assert settings.model_path == "yolov8n.pt"
        assert settings.confidence_threshold == 0.5
        assert settings.iou_threshold == 0.45
        assert settings.target_fps == 15
        assert settings.jpeg_quality == 80
        assert settings.frame_width == 640
        assert settings.frame_height == 480

    def test_custom_settings(self):
        """測試自定義設定"""
        settings = Settings(
            app_name="Test App",
            debug=True,
            video_source=1,
            confidence_threshold=0.7,
            target_fps=30
        )

        assert settings.app_name == "Test App"
        assert settings.debug is True
        assert settings.video_source == 1
        assert settings.confidence_threshold == 0.7
        assert settings.target_fps == 30

    def test_cors_origins_default(self):
        """測試預設 CORS 來源"""
        settings = Settings()

        assert isinstance(settings.cors_origins, list)
        assert "http://localhost:5173" in settings.cors_origins
        assert "http://localhost:3000" in settings.cors_origins

    def test_font_settings(self):
        """測試字型設定"""
        settings = Settings()

        assert settings.font_path == "./static/fonts/NotoSansTC-Regular.ttf"
        assert settings.font_size == 20

    def test_database_path(self):
        """測試資料庫路徑"""
        settings = Settings()

        assert settings.db_path == "sqlite:///./detections.db"

    def test_model_paths(self):
        """測試不同模型路徑"""
        settings_nano = Settings(model_path="yolov8n.pt")
        settings_small = Settings(model_path="yolov8s.pt")
        settings_medium = Settings(model_path="yolov8m.pt")

        assert settings_nano.model_path == "yolov8n.pt"
        assert settings_small.model_path == "yolov8s.pt"
        assert settings_medium.model_path == "yolov8m.pt"

    def test_threshold_ranges(self):
        """測試閾值範圍"""
        # 信心度閾值
        settings_low = Settings(confidence_threshold=0.1)
        settings_high = Settings(confidence_threshold=0.9)

        assert settings_low.confidence_threshold == 0.1
        assert settings_high.confidence_threshold == 0.9

        # IOU 閾值
        settings_iou = Settings(iou_threshold=0.3)
        assert settings_iou.iou_threshold == 0.3

    def test_video_source_types(self):
        """測試不同類型的視訊源"""
        # 整數類型（USB 攝影機）
        settings_usb = Settings(video_source=0)
        assert settings_usb.video_source == 0

        # 字串類型（RTSP URL）
        settings_rtsp = Settings(video_source="rtsp://192.168.1.1:554/stream")
        assert settings_rtsp.video_source == "rtsp://192.168.1.1:554/stream"
