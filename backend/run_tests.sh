#!/bin/bash

# 測試執行腳本
# 此腳本用於運行所有測試並生成覆蓋率報告

echo "========================================"
echo "開始運行測試"
echo "========================================"

# 檢查是否已安裝依賴
if ! python -c "import pytest" 2>/dev/null; then
    echo "正在安裝測試依賴..."
    pip install -r requirements.txt -q
fi

# 運行所有測試
echo ""
echo "運行所有測試..."
python -m pytest tests/ -v

# 運行測試並生成覆蓋率報告
echo ""
echo "========================================"
echo "生成覆蓋率報告..."
echo "========================================"
python -m pytest tests/ --cov=app --cov-report=term-missing --cov-report=html

echo ""
echo "========================================"
echo "測試完成！"
echo "查看覆蓋率報告: htmlcov/index.html"
echo "========================================"
