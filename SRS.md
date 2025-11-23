# 軟體需求規格書：Real-time Object Detection System

## 1. 專案概述 (Project Overview)
本專案旨在開發一套基於 Web 的即時物件偵測系統。系統需整合 **Python FastAPI** 後端進行 AI 推論，並透過 **WebSocket** 將標註後的影像流即時傳輸至 **React** 前端。系統需具備繁體中文顯示能力，並提供儀表板以視覺化偵測數據。

## 2. 技術堆疊 (Tech Stack)

### 2.1 Backend (後端)
* **核心框架:** FastAPI (Python 3.9+)
* **電腦視覺與影像處理:** OpenCV (`cv2`)
* **AI 模型:** YOLOv8 (Ultralytics), 可選用 ONNX Runtime 加速
* **資料庫:** SQLite (透過 SQLAlchemy ORM 管理)
* **通訊協定:** WebSocket (用於影像流), HTTP (用於 API)
* **中文支援:**需整合 PIL (Pillow) 或 FreeType 以在影像上繪製繁體中文字型。

### 2.2 Frontend (前端)
* **核心框架:** React (使用 Vite 建置)
* **UI 樣式:** Tailwind CSS
* **圖標庫:** Lucide React
* **圖表視覺化:** Recharts
* **狀態管理:** React Hooks / Context API

---

## 3. 系統架構與資料流 (System Architecture)

### 3.1 影像處理流程
1.  **影像擷取 (Ingestion):** 後端透過 OpenCV 讀取視訊來源 (USB Webcam 或 RTSP 串流)。
2.  **AI 推論 (Inference):** 影像幀 (Frame) 傳送至 YOLOv8 模型進行物件偵測。
3.  **後處理 (Post-processing):**
    * 取得 Bounding Box 座標與 Class ID。
    * **中文映射:** 將英文 Class ID (如 "person") 轉換為繁體中文 (如 "人")。
    * **繪圖:** 使用 OpenCV/Pillow 將框線與中文字繪製於影像上。
4.  **編碼與傳輸 (Streaming):** 將處理後的影像編碼為 JPEG，並透過 WebSocket 廣播至已連線的前端客戶端。
5.  **數據記錄 (Logging):** 定期 (或事件觸發) 將偵測到的物件統計存入 SQLite。

---

## 4. 功能需求 (Functional Requirements)

### 4.1 後端功能 (Backend)
* **FR-B1: 視訊源管理**
    * 支援讀取本機 USB 攝影機 (ID 0, 1...)。
    * 支援讀取 RTSP 網路串流 (需在設定檔中配置 URL)。
* **FR-B2: 物件偵測核心**
    * 載入 YOLOv8 預訓練模型 (如 `yolov8n.pt` 或 `yolov8s.pt`)。
    * 設定 Confidence Threshold (預設 0.5) 過濾低信心度物件。
* **FR-B3: 繁體中文支援**
    * 系統需內建繁體中文字型檔 (如 `.ttf`)。
    * 實作 `LabelMapper`，將 COCO 資料集標籤轉換為對應中文。
* **FR-B4: WebSocket 串流服務**
    * 建立 `/ws/video` 端點。
    * 當前端連線時，持續發送二進位 (Binary) 的 JPEG 影像數據。
* **FR-B5: 統計數據 API**
    * 提供 HTTP GET `/api/stats`，回傳當前系統狀態 (FPS、偵測到的物件計數)。
    * 提供 HTTP GET `/api/history`，回傳歷史偵測數據供圖表使用。

### 4.2 前端功能 (Frontend)
* **FR-F1: 即時影像檢視器**
    * 透過 WebSocket 連線接收影像數據。
    * 使用 `<canvas>` 或 `<img>` 標籤動態渲染接收到的 Blob 數據。
    * 顯示目前的 FPS 與延遲狀態。
* **FR-F2: 儀表板 (Dashboard)**
    * 使用 **Recharts** 顯示「即時偵測類別分佈」 (圓餅圖)。
    * 顯示「時間序列偵測數量」 (折線圖)。
* **FR-F3: 響應式介面**
    * 使用 **Tailwind CSS** 確保在桌面與行動裝置上版面自適應。
    * 側邊欄或頂部導航列包含：即時影像、歷史數據、系統設定。

---

## 5. 資料庫設計 (Database Schema)

使用 SQLite，透過 SQLAlchemy 定義模型。主要用途為記錄偵測歷史以供 Recharts 繪圖。

**Table: `detection_logs`**

| 欄位名稱 | 類型 | 描述 |
| :--- | :--- | :--- |
| `id` | Integer (PK) | 自動遞增 ID |
| `timestamp` | DateTime | 紀錄時間 (Index) |
| `object_class` | String | 物件類別 (例如: "person", "car") |
| `count` | Integer | 該幀中偵測到的數量 |
| `confidence_avg` | Float | 平均信心指數 |

---

## 6. API 介面定義 (API Specification)

### 6.1 WebSocket
* **Endpoint:** `ws://<host>:<port>/ws/stream`
* **Protocol:**
    * Server -> Client: Binary Data (JPEG image bytes)
    * Client -> Server: Text Command (Optional, e.g., `{"action": "pause"}`)

### 6.2 REST API

* **GET /api/health**
    * 檢查系統是否運作正常。
* **GET /api/config**
    * 取得目前模型設定 (Confidence threshold, Model type)。
* **POST /api/config**
    * 更新設定 (例如切換 RTSP 來源或調整閾值)。
* **GET /api/logs?start_time={iso}&end_time={iso}**
    * 取得指定時間範圍內的偵測統計數據 (供 Recharts 使用)。

---

## 7. 非功能性需求 (Non-Functional Requirements)

* **效能 (Performance):**
    * 影像延遲 (Latency) 需低於 **300ms** (在區域網路環境下)。
    * 後端推論與串流目標 FPS：至少 **15 FPS** (視硬體 GPU 而定，CPU 模式下目標 5-10 FPS)。
* **可維護性 (Maintainability):**
    * 後端需採用模組化設計 (Camera, Model, Streaming 分離)。
    * 前端元件需採用 React Functional Components 與 Hooks。
* **瀏覽器相容性:**
    * 支援 Chrome, Firefox, Safari, Edge 最新版本。

---

## 8. 關鍵實作細節與建議 (Implementation Notes)

1.  **中文繪圖問題:** OpenCV 的 `cv2.putText` 不支援 Unicode (中文)。
    * *解決方案:* 必須將 OpenCV 影像 (NumPy array) 轉為 Pillow (PIL) Image 物件，使用 `ImageDraw` 繪製中文，再轉回 OpenCV 格式。這會消耗效能，建議只在必要時轉換，或優化轉換過程。
2.  **WebSocket 阻塞:** 影像編碼與傳輸不應阻塞主線程。
    * *解決方案:* 使用 FastAPI 的 `async` 特性處理 WebSocket，並考慮將繁重的 AI 推論放在獨立的 Thread 或 Process 中運行。
3.  **前端渲染:**
    * 避免將 WebSocket 接收到的 Blob 轉為 Base64 字串賦值給 `src` (效能較差)。建議使用 `URL.createObjectURL(blob)` 並及時 `revokeObjectURL` 以避免記憶體洩漏。

---

## 9. 實作狀態

✅ **已完成所有需求實作**

### 後端實作
- ✅ FastAPI 應用程式架構
- ✅ YOLOv8 物件偵測整合
- ✅ 繁體中文標籤映射 (LabelMapper)
- ✅ Pillow 中文繪圖支援
- ✅ WebSocket 即時串流服務
- ✅ SQLite 資料庫與 SQLAlchemy ORM
- ✅ REST API 端點 (health, config, stats, logs, history)
- ✅ 攝影機服務（支援 USB 與 RTSP）

### 前端實作
- ✅ React + Vite 專案架構
- ✅ Tailwind CSS 響應式設計
- ✅ WebSocket 客戶端 Hook
- ✅ 即時影像檢視器元件
- ✅ Recharts 數據視覺化儀表板
- ✅ 即時統計卡片
- ✅ 圓餅圖（即時偵測分佈）
- ✅ 長條圖（24 小時統計）
- ✅ 偵測詳情列表

### 文檔與工具
- ✅ 完整 README.md
- ✅ 快速安裝指南 (SETUP.md)
- ✅ 環境設定檔 (.env.example)
- ✅ 一鍵啟動腳本 (start.sh)
- ✅ .gitignore 設定

---

**本規格書已完整實作並可部署使用。**
