# 測試指南

本專案包含完整的測試套件，涵蓋單元測試和 API 整合測試。

## 📋 測試覆蓋範圍

### 單元測試 (Unit Tests)

1. **LabelMapper 測試** (`tests/unit/test_label_mapper.py`)
   - 英文標籤轉繁體中文
   - 繁體中文轉英文標籤
   - 無效標籤處理
   - 雙向轉換一致性
   - COCO 資料集所有標籤覆蓋

2. **Settings 測試** (`tests/unit/test_config.py`)
   - 預設配置值
   - 自定義配置
   - 視訊源類型（USB/RTSP）
   - 模型路徑配置
   - 閾值範圍驗證

3. **DetectionLog 模型測試** (`tests/unit/test_detection_model.py`)
   - 資料庫模型創建
   - 資料查詢和過濾
   - 時間戳排序
   - 轉換為字典格式

4. **ObjectDetector 測試** (`tests/unit/test_detector.py`)
   - 偵測器初始化
   - 統計資料計算
   - 中文標籤映射
   - 繪製偵測結果

5. **CameraService 測試** (`tests/unit/test_camera.py`)
   - 攝影機啟動/停止
   - 讀取影像幀
   - FPS 計算
   - 重新啟動功能
   - 解析度設定

### API 測試 (API Tests)

**API 路由測試** (`tests/api/test_routes.py`)

1. **健康檢查端點**
   - 系統狀態檢查
   - 串流狀態回報

2. **根路徑端點**
   - 歡迎訊息
   - API 文件連結

3. **配置端點**
   - 獲取當前配置
   - 更新信心度閾值
   - 更新 FPS 設定
   - 更新視訊源
   - 配置驗證

4. **統計端點**
   - 即時統計資料
   - FPS 監控
   - 偵測結果統計

5. **日誌端點**
   - 查詢歷史記錄
   - 時間範圍過濾
   - 數量限制
   - 時間格式驗證

6. **歷史摘要端點**
   - 類別統計
   - 平均信心度計算
   - 自定義時間範圍

## 🚀 快速開始

### 安裝依賴

```bash
cd backend
pip install -r requirements.txt
```

### 運行測試

#### 使用腳本（推薦）

```bash
cd backend
./run_tests.sh
```

#### 使用 pytest 命令

```bash
cd backend

# 運行所有測試
pytest

# 運行特定類型的測試
pytest -m unit        # 只運行單元測試
pytest -m api         # 只運行 API 測試

# 運行特定文件
pytest tests/unit/test_label_mapper.py
pytest tests/api/test_routes.py

# 詳細輸出
pytest -v

# 生成覆蓋率報告
pytest --cov=app --cov-report=html
```

## 📊 測試覆蓋率

運行測試後，可以查看覆蓋率報告：

```bash
# 生成 HTML 報告
pytest --cov=app --cov-report=html

# 開啟報告（macOS）
open htmlcov/index.html

# 開啟報告（Linux）
xdg-open htmlcov/index.html
```

## 🔧 測試工具

- **pytest**: 測試框架
- **pytest-asyncio**: 異步測試支援
- **pytest-cov**: 測試覆蓋率報告
- **httpx**: HTTP 測試客戶端
- **unittest.mock**: 模擬外部依賴

## 📝 編寫新測試

### 單元測試範例

```python
import pytest

@pytest.mark.unit
class TestYourComponent:
    def test_your_function(self):
        # Arrange
        input_data = "test"
        expected = "expected_result"

        # Act
        result = your_function(input_data)

        # Assert
        assert result == expected
```

### API 測試範例

```python
import pytest

@pytest.mark.api
class TestYourEndpoint:
    def test_get_endpoint(self, client):
        """測試 GET 端點"""
        response = client.get("/api/your-endpoint")

        assert response.status_code == 200
        data = response.json()
        assert "expected_key" in data

    def test_post_endpoint(self, client):
        """測試 POST 端點"""
        payload = {"key": "value"}
        response = client.post("/api/your-endpoint", json=payload)

        assert response.status_code == 201
```

## 🔄 CI/CD 整合

本專案包含 GitHub Actions workflow 配置 (`.github/workflows/tests.yml`)，會在以下情況自動運行測試：

- 推送到 `main`、`develop` 或 `claude/*` 分支
- 建立 Pull Request 到 `main` 或 `develop` 分支

測試結果會自動上傳到 Codecov。

## 🐛 除錯測試

```bash
# 顯示完整的錯誤訊息
pytest -v --tb=long

# 在第一個失敗時停止
pytest -x

# 只運行上次失敗的測試
pytest --lf

# 顯示測試執行的詳細日誌
pytest -v -s
```

## 📚 測試結構

```
backend/tests/
├── __init__.py
├── conftest.py              # 共用 fixtures
├── README.md               # 測試文件說明
├── unit/                   # 單元測試
│   ├── __init__.py
│   ├── test_label_mapper.py
│   ├── test_config.py
│   ├── test_detection_model.py
│   ├── test_detector.py
│   └── test_camera.py
└── api/                    # API 測試
    ├── __init__.py
    └── test_routes.py
```

## 🎯 測試最佳實踐

1. **測試隔離**: 每個測試應該獨立運行
2. **使用 Fixtures**: 重用測試配置和數據
3. **明確的測試名稱**: 使用描述性的測試方法名稱
4. **AAA 模式**: Arrange（準備）、Act（執行）、Assert（斷言）
5. **Mock 外部依賴**: 使用 mock 隔離外部依賴（如 YOLO 模型、攝影機）
6. **測試邊界條件**: 測試正常情況和異常情況

## 🔗 相關資源

- [pytest 官方文檔](https://docs.pytest.org/)
- [FastAPI 測試文檔](https://fastapi.tiangolo.com/tutorial/testing/)
- [pytest-asyncio 文檔](https://pytest-asyncio.readthedocs.io/)
- [unittest.mock 文檔](https://docs.python.org/3/library/unittest.mock.html)
