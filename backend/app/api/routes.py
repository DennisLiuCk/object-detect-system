from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from app.models.detection import get_db, DetectionLog
from app.services.streaming import streaming_service
from app.core.config import settings

router = APIRouter()


# WebSocket 端點
@router.websocket("/ws/stream")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 影像串流端點"""
    await streaming_service.connect(websocket)
    try:
        while True:
            # 保持連線活躍，接收客戶端訊息（如控制命令）
            data = await websocket.receive_text()
            # 可以在此處理客戶端命令，例如暫停/繼續
    except WebSocketDisconnect:
        streaming_service.disconnect(websocket)


# REST API 端點
@router.get("/health")
async def health_check():
    """健康檢查"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "streaming": streaming_service.is_streaming
    }


@router.get("/config")
async def get_config():
    """取得當前設定"""
    return {
        "model_path": settings.model_path,
        "confidence_threshold": settings.confidence_threshold,
        "iou_threshold": settings.iou_threshold,
        "video_source": settings.video_source,
        "target_fps": settings.target_fps,
        "frame_width": settings.frame_width,
        "frame_height": settings.frame_height
    }


@router.post("/config")
async def update_config(
    confidence_threshold: Optional[float] = None,
    video_source: Optional[str] = None,
    target_fps: Optional[int] = None
):
    """更新設定"""
    updated = {}

    if confidence_threshold is not None:
        if 0 <= confidence_threshold <= 1:
            settings.confidence_threshold = confidence_threshold
            updated["confidence_threshold"] = confidence_threshold
        else:
            raise HTTPException(status_code=400, detail="Confidence threshold 必須介於 0 到 1 之間")

    if video_source is not None:
        # 嘗試轉換為整數（USB 攝影機 ID）
        try:
            video_source = int(video_source)
        except ValueError:
            pass  # 保持為字串（RTSP URL）

        settings.video_source = video_source
        # 重新啟動攝影機
        if streaming_service.is_streaming:
            streaming_service.camera.restart(video_source)
        updated["video_source"] = video_source

    if target_fps is not None:
        if target_fps > 0:
            settings.target_fps = target_fps
            updated["target_fps"] = target_fps
        else:
            raise HTTPException(status_code=400, detail="FPS 必須大於 0")

    return {
        "message": "設定已更新",
        "updated": updated
    }


@router.get("/stats")
async def get_stats():
    """取得即時統計資料"""
    return streaming_service.get_current_stats()


@router.get("/logs")
async def get_logs(
    start_time: Optional[str] = Query(None, description="開始時間 (ISO 格式)"),
    end_time: Optional[str] = Query(None, description="結束時間 (ISO 格式)"),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """取得偵測歷史記錄"""

    query = db.query(DetectionLog)

    # 時間範圍篩選
    if start_time:
        try:
            start_dt = datetime.fromisoformat(start_time)
            query = query.filter(DetectionLog.timestamp >= start_dt)
        except ValueError:
            raise HTTPException(status_code=400, detail="start_time 格式錯誤")

    if end_time:
        try:
            end_dt = datetime.fromisoformat(end_time)
            query = query.filter(DetectionLog.timestamp <= end_dt)
        except ValueError:
            raise HTTPException(status_code=400, detail="end_time 格式錯誤")

    # 排序並限制數量
    logs = query.order_by(DetectionLog.timestamp.desc()).limit(limit).all()

    return {
        "count": len(logs),
        "logs": [log.to_dict() for log in logs]
    }


@router.get("/history/summary")
async def get_history_summary(
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """取得歷史摘要（供圖表使用）"""

    start_time = datetime.now() - timedelta(hours=hours)
    logs = db.query(DetectionLog).filter(
        DetectionLog.timestamp >= start_time
    ).order_by(DetectionLog.timestamp.asc()).all()

    # 按類別統計
    class_stats = {}
    for log in logs:
        if log.object_class not in class_stats:
            class_stats[log.object_class] = {
                "total_count": 0,
                "avg_confidence": 0,
                "data_points": []
            }

        class_stats[log.object_class]["total_count"] += log.count
        class_stats[log.object_class]["data_points"].append({
            "timestamp": log.timestamp.isoformat(),
            "count": log.count,
            "confidence": log.confidence_avg
        })

    # 計算平均信心度
    for class_name in class_stats:
        points = class_stats[class_name]["data_points"]
        if points:
            avg_conf = sum(p["confidence"] for p in points) / len(points)
            class_stats[class_name]["avg_confidence"] = round(avg_conf, 3)

    return {
        "hours": hours,
        "start_time": start_time.isoformat(),
        "end_time": datetime.now().isoformat(),
        "total_logs": len(logs),
        "class_stats": class_stats
    }
