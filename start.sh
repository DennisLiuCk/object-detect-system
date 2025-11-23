#!/bin/bash

# 即時物件偵測系統啟動腳本

set -e

echo "=========================================="
echo "即時物件偵測系統 - 啟動腳本"
echo "=========================================="

# 顏色定義
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 檢查 Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 未安裝${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 已安裝${NC}"

# 檢查 Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js 未安裝${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js 已安裝${NC}"

# 後端設定
echo ""
echo -e "${BLUE}[1/5] 設定後端環境...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo "建立虛擬環境..."
    python3 -m venv venv
fi

source venv/bin/activate

if [ ! -f "venv/installed.flag" ]; then
    echo "安裝 Python 依賴套件..."
    pip install -r requirements.txt
    touch venv/installed.flag
fi

# 下載字型
if [ ! -f "static/fonts/NotoSansTC-Regular.ttf" ]; then
    echo "下載繁體中文字型..."
    python download_font.py
fi

echo -e "${GREEN}✓ 後端環境已就緒${NC}"

# 前端設定
echo ""
echo -e "${BLUE}[2/5] 設定前端環境...${NC}"
cd ../frontend

if [ ! -d "node_modules" ]; then
    echo "安裝 Node.js 依賴套件..."
    npm install
fi

echo -e "${GREEN}✓ 前端環境已就緒${NC}"

# 啟動服務
echo ""
echo -e "${BLUE}[3/5] 啟動後端伺服器...${NC}"
cd ../backend
source venv/bin/activate
python -m app.main &
BACKEND_PID=$!
echo -e "${GREEN}✓ 後端已啟動 (PID: $BACKEND_PID)${NC}"

# 等待後端啟動
sleep 3

echo ""
echo -e "${BLUE}[4/5] 啟動前端伺服器...${NC}"
cd ../frontend
npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}✓ 前端已啟動 (PID: $FRONTEND_PID)${NC}"

echo ""
echo -e "${BLUE}[5/5] 系統已啟動完成！${NC}"
echo ""
echo "=========================================="
echo -e "${GREEN}✓ 系統運行中${NC}"
echo "=========================================="
echo ""
echo "前端 UI:   http://localhost:5173"
echo "後端 API:  http://localhost:8000"
echo "API 文檔:  http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服務"
echo ""

# 捕捉退出信號
trap "echo ''; echo '正在停止服務...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

# 保持腳本運行
wait
