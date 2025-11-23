from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes import router
from app.models.detection import init_db
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """應用程式生命週期管理"""
    # 啟動時執行
    print("=" * 50)
    print(f"🚀 {settings.app_name}")
    print("=" * 50)

    # 初始化資料庫
    init_db()
    print("✓ 資料庫已初始化")

    yield

    # 關閉時執行
    print("✓ 應用程式已關閉")


# 建立 FastAPI 應用程式
app = FastAPI(
    title=settings.app_name,
    description="基於 YOLOv8 的即時物件偵測系統，支援繁體中文標籤顯示",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(router, prefix="/api")


@app.get("/")
async def root():
    """根路徑"""
    return {
        "message": f"歡迎使用 {settings.app_name}",
        "docs": "/docs",
        "websocket": "/api/ws/stream",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
