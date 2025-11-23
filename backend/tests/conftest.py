"""測試配置和共用 fixtures"""
import pytest
import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.models.detection import Base, get_db


@pytest.fixture(scope="function")
def test_db():
    """創建測試資料庫 fixture"""
    # 使用臨時文件作為測試資料庫
    db_fd, db_path = tempfile.mkstemp()
    database_url = f"sqlite:///{db_path}"

    # 創建測試引擎
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False}
    )

    # 創建所有表
    Base.metadata.create_all(bind=engine)

    # 創建 session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        os.close(db_fd)
        os.unlink(db_path)


@pytest.fixture(scope="function")
def client(test_db):
    """創建測試客戶端 fixture"""
    def override_get_db():
        try:
            yield test_db
        finally:
            test_db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_detection_data():
    """提供範例偵測數據"""
    return [
        {
            "bbox": [100, 100, 200, 200],
            "confidence": 0.85,
            "class": "person",
            "class_zh": "人"
        },
        {
            "bbox": [300, 150, 450, 300],
            "confidence": 0.92,
            "class": "car",
            "class_zh": "汽車"
        },
        {
            "bbox": [500, 200, 600, 350],
            "confidence": 0.78,
            "class": "person",
            "class_zh": "人"
        }
    ]
