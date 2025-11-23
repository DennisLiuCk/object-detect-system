from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class DetectionLog(Base):
    """偵測日誌資料表"""
    __tablename__ = "detection_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    object_class = Column(String, nullable=False)
    count = Column(Integer, default=1)
    confidence_avg = Column(Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "object_class": self.object_class,
            "count": self.count,
            "confidence_avg": self.confidence_avg
        }

# 資料庫設定
DB_PATH = os.getenv("DB_PATH", "sqlite:///./detections.db")
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """初始化資料庫"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """取得資料庫 session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
