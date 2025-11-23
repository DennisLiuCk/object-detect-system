"""測試 DetectionLog 資料模型"""
import pytest
from datetime import datetime
from app.models.detection import DetectionLog


@pytest.mark.unit
class TestDetectionLog:
    """DetectionLog 模型單元測試"""

    def test_create_detection_log(self, test_db):
        """測試創建偵測日誌"""
        log = DetectionLog(
            object_class="person",
            count=3,
            confidence_avg=0.85
        )

        test_db.add(log)
        test_db.commit()
        test_db.refresh(log)

        assert log.id is not None
        assert log.object_class == "person"
        assert log.count == 3
        assert log.confidence_avg == 0.85
        assert isinstance(log.timestamp, datetime)

    def test_detection_log_default_count(self, test_db):
        """測試預設計數值"""
        log = DetectionLog(
            object_class="car",
            confidence_avg=0.92
        )

        test_db.add(log)
        test_db.commit()
        test_db.refresh(log)

        assert log.count == 1  # 預設值

    def test_detection_log_to_dict(self, test_db):
        """測試轉換為字典"""
        log = DetectionLog(
            object_class="dog",
            count=2,
            confidence_avg=0.78
        )

        test_db.add(log)
        test_db.commit()
        test_db.refresh(log)

        log_dict = log.to_dict()

        assert isinstance(log_dict, dict)
        assert log_dict["id"] == log.id
        assert log_dict["object_class"] == "dog"
        assert log_dict["count"] == 2
        assert log_dict["confidence_avg"] == 0.78
        assert "timestamp" in log_dict
        assert isinstance(log_dict["timestamp"], str)  # ISO 格式

    def test_multiple_logs(self, test_db):
        """測試多筆日誌記錄"""
        logs = [
            DetectionLog(object_class="person", count=1, confidence_avg=0.85),
            DetectionLog(object_class="car", count=2, confidence_avg=0.92),
            DetectionLog(object_class="bicycle", count=1, confidence_avg=0.78),
        ]

        for log in logs:
            test_db.add(log)
        test_db.commit()

        # 查詢所有記錄
        all_logs = test_db.query(DetectionLog).all()
        assert len(all_logs) == 3

    def test_query_by_class(self, test_db):
        """測試按類別查詢"""
        # 添加多筆記錄
        test_db.add(DetectionLog(object_class="person", count=1, confidence_avg=0.85))
        test_db.add(DetectionLog(object_class="car", count=1, confidence_avg=0.92))
        test_db.add(DetectionLog(object_class="person", count=2, confidence_avg=0.88))
        test_db.commit()

        # 查詢特定類別
        person_logs = test_db.query(DetectionLog).filter(
            DetectionLog.object_class == "person"
        ).all()

        assert len(person_logs) == 2
        assert all(log.object_class == "person" for log in person_logs)

    def test_timestamp_ordering(self, test_db):
        """測試時間戳排序"""
        import time

        # 添加多筆記錄（帶有時間間隔）
        for i in range(3):
            log = DetectionLog(
                object_class=f"object_{i}",
                count=1,
                confidence_avg=0.8
            )
            test_db.add(log)
            test_db.commit()
            if i < 2:
                time.sleep(0.01)  # 小延遲以確保不同時間戳

        # 按時間戳降序排列
        logs = test_db.query(DetectionLog).order_by(
            DetectionLog.timestamp.desc()
        ).all()

        assert len(logs) == 3
        # 驗證時間戳遞減
        for i in range(len(logs) - 1):
            assert logs[i].timestamp >= logs[i + 1].timestamp

    def test_confidence_precision(self, test_db):
        """測試信心度精度"""
        log = DetectionLog(
            object_class="test",
            count=1,
            confidence_avg=0.123456789
        )

        test_db.add(log)
        test_db.commit()
        test_db.refresh(log)

        # 確保浮點數精度保留
        assert abs(log.confidence_avg - 0.123456789) < 1e-6
