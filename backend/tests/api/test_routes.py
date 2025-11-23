"""測試 API 路由"""
import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from app.models.detection import DetectionLog


@pytest.mark.api
class TestHealthEndpoint:
    """健康檢查端點測試"""

    def test_health_check(self, client):
        """測試健康檢查端點"""
        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "app" in data
        assert "streaming" in data


@pytest.mark.api
class TestRootEndpoint:
    """根路徑端點測試"""

    def test_root(self, client):
        """測試根路徑"""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data
        assert "websocket" in data
        assert "health" in data


@pytest.mark.api
class TestConfigEndpoint:
    """配置端點測試"""

    def test_get_config(self, client):
        """測試獲取配置"""
        response = client.get("/api/config")

        assert response.status_code == 200
        data = response.json()

        # 驗證必要的配置欄位
        assert "model_path" in data
        assert "confidence_threshold" in data
        assert "iou_threshold" in data
        assert "video_source" in data
        assert "target_fps" in data
        assert "frame_width" in data
        assert "frame_height" in data

    def test_update_confidence_threshold(self, client):
        """測試更新信心度閾值"""
        response = client.post(
            "/api/config",
            params={"confidence_threshold": 0.7}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "設定已更新"
        assert data["updated"]["confidence_threshold"] == 0.7

    def test_update_confidence_threshold_invalid(self, client):
        """測試無效的信心度閾值"""
        # 超出範圍
        response = client.post(
            "/api/config",
            params={"confidence_threshold": 1.5}
        )

        assert response.status_code == 400

    def test_update_target_fps(self, client):
        """測試更新目標 FPS"""
        response = client.post(
            "/api/config",
            params={"target_fps": 30}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["updated"]["target_fps"] == 30

    def test_update_target_fps_invalid(self, client):
        """測試無效的 FPS 值"""
        response = client.post(
            "/api/config",
            params={"target_fps": -1}
        )

        assert response.status_code == 400

    def test_update_video_source_usb(self, client):
        """測試更新視訊源（USB）"""
        response = client.post(
            "/api/config",
            params={"video_source": "1"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["updated"]["video_source"] == 1

    def test_update_video_source_rtsp(self, client):
        """測試更新視訊源（RTSP）"""
        rtsp_url = "rtsp://192.168.1.1:554/stream"
        response = client.post(
            "/api/config",
            params={"video_source": rtsp_url}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["updated"]["video_source"] == rtsp_url

    def test_update_multiple_configs(self, client):
        """測試同時更新多個配置"""
        response = client.post(
            "/api/config",
            params={
                "confidence_threshold": 0.6,
                "target_fps": 20
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "confidence_threshold" in data["updated"]
        assert "target_fps" in data["updated"]


@pytest.mark.api
class TestStatsEndpoint:
    """統計端點測試"""

    def test_get_stats(self, client):
        """測試獲取統計資料"""
        response = client.get("/api/stats")

        assert response.status_code == 200
        data = response.json()

        # 驗證統計資料結構
        assert "fps" in data
        assert "detections" in data
        assert "stats" in data
        assert "active_connections" in data


@pytest.mark.api
class TestLogsEndpoint:
    """日誌端點測試"""

    def test_get_logs_empty(self, client, test_db):
        """測試獲取空日誌"""
        response = client.get("/api/logs")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert data["logs"] == []

    def test_get_logs_with_data(self, client, test_db):
        """測試獲取有數據的日誌"""
        # 添加測試數據
        logs = [
            DetectionLog(object_class="person", count=3, confidence_avg=0.85),
            DetectionLog(object_class="car", count=2, confidence_avg=0.92),
            DetectionLog(object_class="dog", count=1, confidence_avg=0.78),
        ]
        for log in logs:
            test_db.add(log)
        test_db.commit()

        response = client.get("/api/logs")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 3
        assert len(data["logs"]) == 3

    def test_get_logs_with_limit(self, client, test_db):
        """測試限制日誌數量"""
        # 添加 10 筆測試數據
        for i in range(10):
            log = DetectionLog(
                object_class=f"object_{i}",
                count=1,
                confidence_avg=0.8
            )
            test_db.add(log)
        test_db.commit()

        response = client.get("/api/logs?limit=5")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 5

    def test_get_logs_with_time_filter(self, client, test_db):
        """測試時間範圍過濾"""
        now = datetime.now()

        # 添加不同時間的日誌
        old_log = DetectionLog(
            object_class="old",
            count=1,
            confidence_avg=0.8
        )
        old_log.timestamp = now - timedelta(hours=2)

        recent_log = DetectionLog(
            object_class="recent",
            count=1,
            confidence_avg=0.9
        )
        recent_log.timestamp = now - timedelta(minutes=30)

        test_db.add(old_log)
        test_db.add(recent_log)
        test_db.commit()

        # 查詢最近 1 小時的日誌
        start_time = (now - timedelta(hours=1)).isoformat()
        response = client.get(f"/api/logs?start_time={start_time}")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert data["logs"][0]["object_class"] == "recent"

    def test_get_logs_invalid_time_format(self, client):
        """測試無效的時間格式"""
        response = client.get("/api/logs?start_time=invalid-time")

        assert response.status_code == 400


@pytest.mark.api
class TestHistorySummaryEndpoint:
    """歷史摘要端點測試"""

    def test_get_history_summary_empty(self, client, test_db):
        """測試空歷史摘要"""
        response = client.get("/api/history/summary")

        assert response.status_code == 200
        data = response.json()
        assert "hours" in data
        assert "start_time" in data
        assert "end_time" in data
        assert "total_logs" in data
        assert "class_stats" in data
        assert data["total_logs"] == 0

    def test_get_history_summary_with_data(self, client, test_db):
        """測試有數據的歷史摘要"""
        # 添加測試數據
        now = datetime.now()

        logs = [
            DetectionLog(object_class="person", count=3, confidence_avg=0.85),
            DetectionLog(object_class="person", count=2, confidence_avg=0.88),
            DetectionLog(object_class="car", count=1, confidence_avg=0.92),
        ]

        for log in logs:
            log.timestamp = now - timedelta(hours=1)
            test_db.add(log)
        test_db.commit()

        response = client.get("/api/history/summary?hours=24")

        assert response.status_code == 200
        data = response.json()

        assert data["total_logs"] == 3
        assert "person" in data["class_stats"]
        assert "car" in data["class_stats"]

        # 檢查 person 的統計
        person_stats = data["class_stats"]["person"]
        assert person_stats["total_count"] == 5  # 3 + 2
        assert len(person_stats["data_points"]) == 2

    def test_get_history_summary_custom_hours(self, client, test_db):
        """測試自定義時間範圍"""
        response = client.get("/api/history/summary?hours=48")

        assert response.status_code == 200
        data = response.json()
        assert data["hours"] == 48

    def test_get_history_summary_avg_confidence(self, client, test_db):
        """測試平均信心度計算"""
        now = datetime.now()

        logs = [
            DetectionLog(object_class="cat", count=1, confidence_avg=0.8),
            DetectionLog(object_class="cat", count=1, confidence_avg=0.9),
        ]

        for log in logs:
            log.timestamp = now - timedelta(hours=1)
            test_db.add(log)
        test_db.commit()

        response = client.get("/api/history/summary")

        assert response.status_code == 200
        data = response.json()

        cat_stats = data["class_stats"]["cat"]
        # 平均信心度應該是 (0.8 + 0.9) / 2 = 0.85
        assert abs(cat_stats["avg_confidence"] - 0.85) < 0.01
