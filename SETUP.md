# 快速安裝指南

## 方法 1: 一鍵啟動（推薦）

### Linux / macOS

```bash
chmod +x start.sh
./start.sh
```

### Windows

```powershell
# 後端
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python download_font.py
python -m app.main

# 前端（新視窗）
cd frontend
npm install
npm run dev
```

## 方法 2: 手動安裝

### 步驟 1: 後端設定

```bash
cd backend

# 建立虛擬環境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 下載繁體中文字型
python download_font.py

# (選配) 設定環境變數
cp .env.example .env
# 編輯 .env 檔案

# 啟動後端
python -m app.main
```

後端應該在 `http://localhost:8000` 執行

### 步驟 2: 前端設定

開啟新的終端視窗：

```bash
cd frontend

# 安裝依賴
npm install

# 啟動開發伺服器
npm run dev
```

前端應該在 `http://localhost:5173` 執行

## 驗證安裝

1. 訪問 `http://localhost:8000/docs` - 應該看到 FastAPI 文檔
2. 訪問 `http://localhost:5173` - 應該看到前端介面
3. 點擊「即時影像」分頁 - 應該能看到 WebSocket 連線

## 常見問題

### Q: YOLOv8 模型下載失敗

A: 模型會在首次執行時自動下載。如果失敗，請手動下載：

```bash
cd backend
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

### Q: 攝影機無法開啟

A: 預設使用攝影機 ID 0。如果失敗，可以在 `.env` 中修改：

```env
VIDEO_SOURCE=1  # 嘗試不同的 ID
```

### Q: 中文字型無法顯示

A: 確保字型檔案存在：

```bash
ls backend/static/fonts/NotoSansTC-Regular.ttf
```

如果不存在，執行：

```bash
cd backend
python download_font.py
```

## 系統需求

- **作業系統**: Linux, macOS, Windows
- **Python**: 3.9+
- **Node.js**: 16+
- **RAM**: 最低 4GB (建議 8GB+)
- **攝影機**: USB 攝影機或 RTSP 串流源（選配）
- **GPU**: 選配（可大幅提升效能）

## 下一步

安裝完成後，請參考 [README.md](README.md) 了解詳細使用說明。
