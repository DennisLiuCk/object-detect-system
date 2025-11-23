"""測試 CameraService"""
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from app.services.camera import CameraService


@pytest.mark.unit
class TestCameraService:
    """CameraService 單元測試"""

    @patch('app.services.camera.cv2.VideoCapture')
    def test_init_camera(self, mock_video_capture):
        """測試初始化攝影機服務"""
        camera = CameraService(source=0)

        assert camera.source == 0
        assert camera.cap is None
        assert camera.is_running is False
        assert camera.fps == 0
        assert camera.frame_count == 0

    @patch('app.services.camera.cv2.VideoCapture')
    def test_start_camera_success(self, mock_video_capture):
        """測試成功啟動攝影機"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        result = camera.start()

        assert result is True
        assert camera.is_running is True
        assert camera.cap is not None
        mock_video_capture.assert_called_once_with(0)

    @patch('app.services.camera.cv2.VideoCapture')
    def test_start_camera_failure(self, mock_video_capture):
        """測試攝影機啟動失敗"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = False
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        result = camera.start()

        assert result is False
        assert camera.is_running is False

    @patch('app.services.camera.cv2.VideoCapture')
    def test_read_frame_success(self, mock_video_capture):
        """測試成功讀取影像幀"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        mock_cap.read.return_value = (True, mock_frame)
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()
        frame = camera.read_frame()

        assert frame is not None
        assert isinstance(frame, np.ndarray)
        assert camera.frame_count == 1

    @patch('app.services.camera.cv2.VideoCapture')
    def test_read_frame_failure(self, mock_video_capture):
        """測試讀取影像幀失敗"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (False, None)
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()
        frame = camera.read_frame()

        assert frame is None

    @patch('app.services.camera.cv2.VideoCapture')
    def test_read_frame_not_running(self, mock_video_capture):
        """測試在未運行狀態下讀取影像"""
        camera = CameraService(source=0)
        frame = camera.read_frame()

        assert frame is None

    @patch('app.services.camera.cv2.VideoCapture')
    def test_stop_camera(self, mock_video_capture):
        """測試停止攝影機"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()
        camera.stop()

        assert camera.is_running is False
        mock_cap.release.assert_called_once()

    @patch('app.services.camera.cv2.VideoCapture')
    def test_get_fps(self, mock_video_capture):
        """測試獲取 FPS"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()
        camera.fps = 29.97

        fps = camera.get_fps()
        assert fps == 29.97  # 四捨五入到兩位小數

    @patch('app.services.camera.cv2.VideoCapture')
    @patch('app.services.camera.time.sleep')
    def test_restart_camera(self, mock_sleep, mock_video_capture):
        """測試重新啟動攝影機"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()

        # 重新啟動使用新的源
        result = camera.restart(new_source=1)

        assert result is True
        assert camera.source == 1
        mock_sleep.assert_called_once_with(0.5)

    @patch('app.services.camera.cv2.VideoCapture')
    def test_restart_camera_same_source(self, mock_video_capture):
        """測試使用相同源重新啟動"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()
        original_source = camera.source

        result = camera.restart()

        assert result is True
        assert camera.source == original_source

    @patch('app.services.camera.cv2.VideoCapture')
    def test_fps_calculation(self, mock_video_capture):
        """測試 FPS 計算"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        mock_cap.read.return_value = (True, mock_frame)
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()

        # 讀取多個幀
        for _ in range(10):
            camera.read_frame()

        # FPS 應該已經計算
        assert camera.frame_count == 10
        assert camera.fps > 0

    @patch('app.services.camera.cv2.VideoCapture')
    def test_resolution_settings(self, mock_video_capture):
        """測試解析度設定"""
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_video_capture.return_value = mock_cap

        camera = CameraService(source=0)
        camera.start()

        # 驗證解析度設定被調用
        assert mock_cap.set.called
        # cv2.CAP_PROP_FRAME_WIDTH 和 CAP_PROP_FRAME_HEIGHT 應該被設置
