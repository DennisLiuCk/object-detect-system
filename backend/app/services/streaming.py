import cv2
import asyncio
from fastapi import WebSocket
from typing import Set, List, Dict
import numpy as np
from datetime import datetime

from app.services.camera import CameraService
from app.services.detector import ObjectDetector
from app.models.detection import SessionLocal, DetectionLog
from app.core.config import settings


class StreamingService:
    """WebSocket 串流服務"""

    def __init__(self):
        self.camera = CameraService()
        self.detector = ObjectDetector()
        self.active_connections: Set[WebSocket] = set()
        self.is_streaming = False
        self.current_detections: List[Dict] = []
        self.stats: Dict = {}

    async def connect(self, websocket: WebSocket):
        """新增 WebSocket 連線"""
        await websocket.accept()
        self.active_connections.add(websocket)
        print(f"✓ WebSocket 已連線，目前連線數: {len(self.active_connections)}")

        # 如果是第一個連線，啟動串流
        if len(self.active_connections) == 1 and not self.is_streaming:
            await self.start_streaming()

    def disconnect(self, websocket: WebSocket):
        """移除 WebSocket 連線"""
        self.active_connections.discard(websocket)
        print(f"✓ WebSocket 已斷線，目前連線數: {len(self.active_connections)}")

        # 如果沒有連線了，停止串流
        if len(self.active_connections) == 0:
            self.stop_streaming()

    async def start_streaming(self):
        """啟動影像串流"""
        if self.is_streaming:
            return

        if not self.camera.start():
            print("✗ 無法啟動攝影機")
            return

        self.is_streaming = True
        print("✓ 開始串流")

        # 啟動串流任務
        asyncio.create_task(self.stream_loop())

    def stop_streaming(self):
        """停止影像串流"""
        self.is_streaming = False
        self.camera.stop()
        print("✓ 串流已停止")

    async def stream_loop(self):
        """串流主迴圈"""
        frame_interval = 1.0 / settings.target_fps
        last_log_time = datetime.now()

        while self.is_streaming and len(self.active_connections) > 0:
            loop_start = asyncio.get_event_loop().time()

            # 讀取影像幀
            frame = self.camera.read_frame()
            if frame is None:
                await asyncio.sleep(0.1)
                continue

            # 執行物件偵測
            annotated_frame, detections = self.detector.detect(frame)
            self.current_detections = detections

            # 計算統計資料
            self.stats = self.detector.get_stats(detections)

            # 編碼為 JPEG
            _, buffer = cv2.imencode(
                '.jpg',
                annotated_frame,
                [cv2.IMWRITE_JPEG_QUALITY, settings.jpeg_quality]
            )
            frame_bytes = buffer.tobytes()

            # 廣播至所有連線的客戶端
            await self.broadcast(frame_bytes)

            # 定期記錄至資料庫（每 5 秒）
            now = datetime.now()
            if (now - last_log_time).seconds >= 5:
                await self.log_detections(detections)
                last_log_time = now

            # 控制 FPS
            elapsed = asyncio.get_event_loop().time() - loop_start
            sleep_time = max(0, frame_interval - elapsed)
            await asyncio.sleep(sleep_time)

    async def broadcast(self, data: bytes):
        """廣播數據至所有連線"""
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_bytes(data)
            except Exception as e:
                print(f"⚠ 發送失敗: {e}")
                disconnected.add(connection)

        # 移除斷線的連線
        for connection in disconnected:
            self.disconnect(connection)

    async def log_detections(self, detections: List[Dict]):
        """記錄偵測結果至資料庫"""
        if not detections:
            return

        db = SessionLocal()
        try:
            stats = self.detector.get_stats(detections)

            for class_name, data in stats.items():
                log = DetectionLog(
                    object_class=class_name,
                    count=data["count"],
                    confidence_avg=data["avg_confidence"]
                )
                db.add(log)

            db.commit()
        except Exception as e:
            print(f"⚠ 記錄資料庫失敗: {e}")
            db.rollback()
        finally:
            db.close()

    def get_current_stats(self) -> Dict:
        """取得當前統計資料"""
        return {
            "fps": self.camera.get_fps(),
            "detections": self.current_detections,
            "stats": self.stats,
            "active_connections": len(self.active_connections)
        }

# 全域串流服務實例
streaming_service = StreamingService()
