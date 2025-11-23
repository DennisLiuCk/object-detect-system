# 測試文件說明

本專案使用 pytest 進行測試，包含單元測試和 API 整合測試。

## 測試結構

```
tests/
├── __init__.py
├── conftest.py           # 共用測試配置和 fixtures
├── README.md            # 本文件
├── unit/                # 單元測試
│   ├── test_label_mapper.py    # 標籤映射器測試
│   ├── test_config.py          # 配置測試
│   ├── test_detection_model.py # 資料模型測試
│   ├── test_detector.py        # 物件偵測器測試
│   └── test_camera.py          # 攝影機服務測試
└── api/                 # API 測試
    └── test_routes.py          # API 路由測試
```

## 安裝測試依賴

```bash
cd backend
pip install -r requirements.txt
```

## 運行測試

### 運行所有測試
```bash
pytest
```

### 運行特定測試類型
```bash
# 只運行單元測試
pytest -m unit

# 只運行 API 測試
pytest -m api
```

### 運行特定測試文件
```bash
pytest tests/unit/test_label_mapper.py
pytest tests/api/test_routes.py
```

### 生成測試覆蓋率報告
```bash
pytest --cov=app --cov-report=html
```

查看報告：
```bash
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### 詳細輸出
```bash
pytest -v
```

### 只顯示失敗的測試
```bash
pytest -x  # 遇到第一個失敗就停止
pytest --lf  # 只運行上次失敗的測試
```

## 測試覆蓋範圍

- **單元測試**：
  - `LabelMapper`：英文/中文標籤轉換
  - `Settings`：應用程式配置
  - `DetectionLog`：資料庫模型
  - `ObjectDetector`：物件偵測邏輯（使用 mock）
  - `CameraService`：攝影機服務（使用 mock）

- **API 測試**：
  - 健康檢查端點
  - 配置管理端點
  - 統計資料端點
  - 日誌查詢端點
  - 歷史摘要端點

## 編寫新測試

### 單元測試範例
```python
import pytest

@pytest.mark.unit
class TestYourClass:
    def test_your_function(self):
        # Arrange
        expected = "result"

        # Act
        actual = your_function()

        # Assert
        assert actual == expected
```

### API 測試範例
```python
import pytest

@pytest.mark.api
class TestYourEndpoint:
    def test_get_endpoint(self, client):
        response = client.get("/api/your-endpoint")

        assert response.status_code == 200
        data = response.json()
        assert "key" in data
```

## 使用的測試工具

- **pytest**：測試框架
- **pytest-asyncio**：異步測試支援
- **pytest-cov**：測試覆蓋率
- **httpx**：HTTP 測試客戶端
- **unittest.mock**：模擬物件

## CI/CD 整合

可以將測試整合到 CI/CD 流程中：

```yaml
# GitHub Actions 範例
- name: Run tests
  run: |
    cd backend
    pip install -r requirements.txt
    pytest --cov=app --cov-report=xml

- name: Upload coverage
  uses: codecov/codecov-action@v3
```
