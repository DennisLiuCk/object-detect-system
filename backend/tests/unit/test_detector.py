"""測試 ObjectDetector 服務"""
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import sys

# Mock ultralytics 模組以避免真實導入
sys.modules['ultralytics'] = MagicMock()

from app.services.detector import ObjectDetector


@pytest.mark.unit
class TestObjectDetector:
    """ObjectDetector 單元測試"""

    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_init_detector(self, mock_font, mock_yolo):
        """測試初始化偵測器"""
        detector = ObjectDetector()

        assert detector.model is not None
        assert detector.label_mapper is not None
        mock_yolo.assert_called_once()

    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_get_stats(self, mock_font, mock_yolo, sample_detection_data):
        """測試統計資料計算"""
        detector = ObjectDetector()
        stats = detector.get_stats(sample_detection_data)

        # 檢查統計資料結構
        assert "person" in stats
        assert "car" in stats

        # person 有 2 個偵測
        assert stats["person"]["count"] == 2
        assert len(stats["person"]["confidences"]) == 2

        # car 有 1 個偵測
        assert stats["car"]["count"] == 1
        assert len(stats["car"]["confidences"]) == 1

        # 檢查平均信心度
        expected_person_avg = (0.85 + 0.78) / 2
        assert abs(stats["person"]["avg_confidence"] - expected_person_avg) < 0.01
        assert stats["car"]["avg_confidence"] == 0.92

    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_get_stats_empty(self, mock_font, mock_yolo):
        """測試空偵測結果的統計"""
        detector = ObjectDetector()
        stats = detector.get_stats([])

        assert stats == {}

    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_get_stats_single_class(self, mock_font, mock_yolo):
        """測試單一類別的統計"""
        detector = ObjectDetector()
        detections = [
            {"bbox": [0, 0, 100, 100], "confidence": 0.9, "class": "dog", "class_zh": "狗"},
            {"bbox": [100, 100, 200, 200], "confidence": 0.8, "class": "dog", "class_zh": "狗"},
        ]

        stats = detector.get_stats(detections)

        assert len(stats) == 1
        assert stats["dog"]["count"] == 2
        assert abs(stats["dog"]["avg_confidence"] - 0.85) < 0.001

    @patch('app.services.detector.cv2')
    @patch('app.services.detector.Image')
    @patch('app.services.detector.ImageDraw')
    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_detect_method_called(self, mock_font, mock_yolo, mock_draw, mock_image, mock_cv2):
        """測試 detect 方法被正確調用"""
        # 設置 mock
        mock_model = MagicMock()
        mock_yolo.return_value = mock_model

        # Mock 偵測結果
        mock_result = MagicMock()
        mock_box = MagicMock()

        # Mock xyxy[0].cpu().numpy() 鏈式調用
        mock_xyxy_tensor = MagicMock()
        mock_xyxy_tensor.cpu.return_value.numpy.return_value = np.array([100, 100, 200, 200])
        mock_box.xyxy = [mock_xyxy_tensor]
        mock_box.conf = [0.85]
        mock_box.cls = [0]

        mock_result.boxes = [mock_box]
        mock_model.return_value = [mock_result]
        mock_model.names = {0: "person"}

        # Mock cv2 和 PIL
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        mock_cv2.cvtColor.return_value = frame
        mock_cv2.COLOR_BGR2RGB = 4
        mock_cv2.COLOR_RGB2BGR = 5

        mock_pil_image = MagicMock()
        mock_image.fromarray.return_value = mock_pil_image

        detector = ObjectDetector()

        # 呼叫 detect
        annotated_frame, detections = detector.detect(frame)

        # 驗證模型被調用
        mock_model.assert_called_once()
        assert len(detections) == 1
        assert detections[0]["class"] == "person"
        assert detections[0]["confidence"] == 0.85

    @patch('app.services.detector.cv2')
    @patch('app.services.detector.Image')
    @patch('app.services.detector.ImageDraw')
    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_draw_detections(self, mock_font, mock_yolo, mock_draw, mock_image, mock_cv2, sample_detection_data):
        """測試繪製偵測結果"""
        detector = ObjectDetector()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        # Mock cv2.cvtColor 返回相同的 frame
        mock_cv2.cvtColor.return_value = frame
        mock_cv2.COLOR_BGR2RGB = 4
        mock_cv2.COLOR_RGB2BGR = 5

        # Mock PIL Image
        mock_pil_image = MagicMock()
        mock_image.fromarray.return_value = mock_pil_image
        mock_image_array = MagicMock()
        mock_image_array.__array__ = lambda: frame

        # 呼叫繪製方法
        annotated_frame = detector.draw_detections(frame, sample_detection_data)

        # 確保返回的是 numpy array
        assert isinstance(annotated_frame, np.ndarray)

    @patch('app.services.detector.cv2')
    @patch('app.services.detector.Image')
    @patch('app.services.detector.ImageDraw')
    @patch('app.services.detector.YOLO')
    @patch('app.services.detector.ImageFont')
    def test_chinese_label_mapping(self, mock_font, mock_yolo, mock_draw, mock_image, mock_cv2):
        """測試中文標籤映射"""
        mock_model = MagicMock()
        mock_yolo.return_value = mock_model

        # Mock 偵測結果
        mock_result = MagicMock()
        mock_box = MagicMock()

        # Mock xyxy[0].cpu().numpy() 鏈式調用
        mock_xyxy_tensor = MagicMock()
        mock_xyxy_tensor.cpu.return_value.numpy.return_value = np.array([100, 100, 200, 200])
        mock_box.xyxy = [mock_xyxy_tensor]
        mock_box.conf = [0.9]
        mock_box.cls = [2]  # car

        mock_result.boxes = [mock_box]
        mock_model.return_value = [mock_result]
        mock_model.names = {2: "car"}

        # Mock cv2 和 PIL
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        mock_cv2.cvtColor.return_value = frame
        mock_cv2.COLOR_BGR2RGB = 4
        mock_cv2.COLOR_RGB2BGR = 5

        mock_pil_image = MagicMock()
        mock_image.fromarray.return_value = mock_pil_image

        detector = ObjectDetector()

        _, detections = detector.detect(frame)

        assert detections[0]["class"] == "car"
        assert detections[0]["class_zh"] == "汽車"
