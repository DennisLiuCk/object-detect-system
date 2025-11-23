# 即時物件偵測系統 (Real-time Object Detection System)

基於 **YOLOv8** 與 **FastAPI** 的即時物件偵測系統，支援繁體中文標籤顯示，提供 WebSocket 即時串流與數據視覺化儀表板。

![System Architecture](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi)
![Frontend](https://img.shields.io/badge/Frontend-React-61DAFB?style=for-the-badge&logo=react)
![AI Model](https://img.shields.io/badge/AI-YOLOv8-FF6F00?style=for-the-badge)

## 📋 目錄

- [功能特色](#功能特色)
- [技術堆疊](#技術堆疊)
- [系統架構](#系統架構)
- [快速開始](#快速開始)
- [詳細安裝步驟](#詳細安裝步驟)
- [使用說明](#使用說明)
- [API 文檔](#api-文檔)
- [設定選項](#設定選項)
- [故障排除](#故障排除)
- [效能優化](#效能優化)

---

## ✨ 功能特色

- **即時物件偵測**: 使用 YOLOv8 進行高效能物件偵測
- **繁體中文支援**: 自動將物件類別翻譯為繁體中文
- **WebSocket 串流**: 低延遲影像串流技術
- **數據視覺化**: 使用 Recharts 提供互動式圖表
- **多視訊源支援**: 支援 USB 攝影機與 RTSP 網路串流
- **歷史數據記錄**: SQLite 資料庫記錄偵測歷史
- **響應式介面**: 支援桌面與行動裝置

---

## 🛠 技術堆疊

### 後端 (Backend)
- **FastAPI**: 高效能 Python Web 框架
- **YOLOv8** (Ultralytics): 最新的物件偵測模型
- **OpenCV**: 電腦視覺與影像處理
- **SQLAlchemy**: ORM 資料庫管理
- **WebSocket**: 即時雙向通訊

### 前端 (Frontend)
- **React 18**: 現代化前端框架
- **Vite**: 快速建置工具
- **Tailwind CSS**: 實用優先的 CSS 框架
- **Recharts**: 資料視覺化圖表庫
- **Lucide React**: 精美的圖標庫

---

## 🏗 系統架構

```
┌─────────────┐         WebSocket          ┌─────────────┐
│   React     │◄─────────────────────────►│   FastAPI   │
│  Frontend   │         (影像串流)          │   Backend   │
└─────────────┘                            └─────────────┘
      │                                           │
      │ HTTP REST API                             │
      │ (統計資料、設定)                            │
      └───────────────────────────────────────────┤
                                                  │
                                    ┌─────────────▼──────────┐
                                    │   YOLOv8 Detector      │
                                    │   + 中文標籤映射        │
                                    └─────────────┬──────────┘
                                                  │
                                    ┌─────────────▼──────────┐
                                    │   Camera Service       │
                                    │   (USB / RTSP)         │
                                    └────────────────────────┘
                                                  │
                                    ┌─────────────▼──────────┐
                                    │   SQLite Database      │
                                    │   (偵測歷史記錄)        │
                                    └────────────────────────┘
```

---

## 🚀 快速開始

### 前置需求

- **Python**: 3.9 或更高版本
- **Node.js**: 16 或更高版本
- **攝影機**: USB 攝影機或 RTSP 串流源（選配）

### 一鍵啟動（開發模式）

```bash
# 1. Clone 專案
git clone <repository-url>
cd object-detect-system

# 2. 啟動後端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python download_font.py  # 下載繁體中文字型
python -m app.main

# 3. 啟動前端（新終端視窗）
cd frontend
npm install
npm run dev
```

訪問 `http://localhost:5173` 即可使用系統！

---

## 📦 詳細安裝步驟

### 後端設定

#### 1. 建立虛擬環境並安裝依賴

```bash
cd backend
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

# 安裝依賴套件
pip install -r requirements.txt
```

#### 2. 下載 YOLOv8 模型

```bash
# YOLOv8 會在首次執行時自動下載模型
# 或手動下載：
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

#### 3. 下載繁體中文字型

```bash
python download_font.py
```

或手動下載 [Noto Sans TC](https://fonts.google.com/noto/specimen/Noto+Sans+TC) 並放置於 `backend/static/fonts/`

#### 4. 設定環境變數（選配）

```bash
cp .env.example .env
# 編輯 .env 檔案調整設定
```

#### 5. 啟動後端伺服器

```bash
# 開發模式（自動重載）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或直接執行
python -m app.main
```

後端 API 文檔: `http://localhost:8000/docs`

### 前端設定

#### 1. 安裝 Node.js 依賴

```bash
cd frontend
npm install
```

#### 2. 啟動開發伺服器

```bash
npm run dev
```

訪問 `http://localhost:5173`

#### 3. 建置生產版本

```bash
npm run build
npm run preview  # 預覽生產版本
```

---

## 📖 使用說明

### 1. 即時影像檢視

- 點擊「即時影像」分頁
- 系統會自動連線至 WebSocket 串流
- 即時顯示偵測結果與繁體中文標籤
- 右上角顯示連線狀態與延遲時間

### 2. 數據儀表板

- 點擊「數據儀表板」分頁
- **即時統計卡片**: FPS、偵測物件數、活躍連線數
- **即時偵測分佈（圓餅圖）**: 當前幀偵測到的物件類別分佈
- **24 小時統計（長條圖）**: 歷史偵測數據統計
- **偵測詳情列表**: 當前偵測物件的詳細資訊

### 3. 切換視訊源

透過 API 動態切換視訊源：

```bash
# 切換至 USB 攝影機 0
curl -X POST "http://localhost:8000/api/config" \
  -H "Content-Type: application/json" \
  -d '{"video_source": "0"}'

# 切換至 RTSP 串流
curl -X POST "http://localhost:8000/api/config" \
  -H "Content-Type: application/json" \
  -d '{"video_source": "rtsp://username:password@192.168.1.100:554/stream"}'
```

---

## 📡 API 文檔

### WebSocket

#### `ws://localhost:8000/api/ws/stream`

即時影像串流端點

- **協定**: Binary (JPEG images)
- **方向**: Server → Client

### REST API

#### `GET /api/health`

健康檢查

**回應範例**:
```json
{
  "status": "healthy",
  "app": "Real-time Object Detection System",
  "streaming": true
}
```

#### `GET /api/config`

取得當前設定

**回應範例**:
```json
{
  "model_path": "yolov8n.pt",
  "confidence_threshold": 0.5,
  "video_source": 0,
  "target_fps": 15
}
```

#### `POST /api/config`

更新系統設定

**請求參數**:
- `confidence_threshold` (float): 信心度閾值 (0.0-1.0)
- `video_source` (string | int): 視訊源
- `target_fps` (int): 目標 FPS

#### `GET /api/stats`

取得即時統計資料

**回應範例**:
```json
{
  "fps": 14.5,
  "detections": [...],
  "stats": {...},
  "active_connections": 1
}
```

#### `GET /api/logs?start_time=...&end_time=...&limit=100`

取得偵測歷史記錄

#### `GET /api/history/summary?hours=24`

取得歷史摘要（供圖表使用）

---

## ⚙️ 設定選項

### 後端設定 (`.env`)

| 變數名稱 | 預設值 | 說明 |
|---------|--------|------|
| `VIDEO_SOURCE` | `0` | 視訊源 (0=USB, RTSP URL) |
| `MODEL_PATH` | `yolov8n.pt` | YOLOv8 模型路徑 |
| `CONFIDENCE_THRESHOLD` | `0.5` | 偵測信心度閾值 |
| `TARGET_FPS` | `15` | 目標 FPS |
| `FRAME_WIDTH` | `640` | 影像寬度 |
| `FRAME_HEIGHT` | `480` | 影像高度 |
| `JPEG_QUALITY` | `80` | JPEG 壓縮品質 (1-100) |

### YOLOv8 模型選擇

| 模型 | 大小 | mAP | 速度 | 建議使用場景 |
|------|------|-----|------|--------------|
| `yolov8n.pt` | 6.2 MB | 37.3 | 最快 | CPU / 即時應用 |
| `yolov8s.pt` | 21.5 MB | 44.9 | 快 | GPU / 平衡 |
| `yolov8m.pt` | 49.7 MB | 50.2 | 中 | GPU / 高準確度 |
| `yolov8l.pt` | 83.7 MB | 52.9 | 慢 | GPU / 最高準確度 |

---

## 🔧 故障排除

### 問題 1: 無法開啟攝影機

**錯誤訊息**: `✗ 無法開啟視訊源: 0`

**解決方案**:
1. 確認攝影機已連接並被系統識別
2. Linux 用戶檢查權限: `sudo usermod -a -G video $USER`
3. 嘗試切換攝影機 ID: 0, 1, 2...

### 問題 2: WebSocket 連線失敗

**錯誤訊息**: `WebSocket 錯誤`

**解決方案**:
1. 確認後端伺服器正在執行 (`http://localhost:8000/docs`)
2. 檢查防火牆設定
3. 確認前端 WebSocket URL 正確 (檢查 `VideoStream.jsx`)

### 問題 3: 中文字型顯示為方塊

**解決方案**:
```bash
# 重新下載字型
cd backend
python download_font.py

# 或手動下載並放置
mkdir -p static/fonts
# 將 .ttf 字型檔放入該目錄
```

### 問題 4: 偵測 FPS 過低

**解決方案**:
1. 降低解析度: 修改 `.env` 中的 `FRAME_WIDTH` 和 `FRAME_HEIGHT`
2. 使用更輕量的模型: `yolov8n.pt`
3. 調高 `CONFIDENCE_THRESHOLD` 減少偵測數量
4. 使用 GPU 加速（需安裝 CUDA）

---

## 🚀 效能優化

### 1. 使用 GPU 加速

```bash
# 安裝 CUDA 版本的 PyTorch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

YOLOv8 會自動偵測並使用 GPU。

### 2. 調整影像品質

降低 JPEG 壓縮品質可減少網路頻寬:

```env
JPEG_QUALITY=60  # 降低至 60
```

### 3. 限制偵測區域

在 `detector.py` 中添加 ROI (Region of Interest) 邏輯。

### 4. 使用 ONNX Runtime

將 YOLOv8 轉換為 ONNX 格式以提升推論速度:

```python
# 匯出 ONNX
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
model.export(format='onnx')
```

---

## 📝 授權

MIT License

---

## 🤝 貢獻

歡迎提交 Issue 或 Pull Request！

---

## 📧 聯絡方式

如有問題或建議，請開啟 Issue。

---

## 🌟 致謝

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Recharts](https://recharts.org/)

---

## 📸 螢幕截圖

### 即時影像檢視
![Live Stream](docs/screenshot-stream.png)

### 數據儀表板
![Dashboard](docs/screenshot-dashboard.png)

---

**Built with ❤️ using YOLOv8 & FastAPI**
