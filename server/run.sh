#!/bin/bash

echo "=== 灵犀古籍AI 启动脚本 ==="

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python -m venv venv
fi

source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

echo "安装依赖..."
pip install -r requirements.txt -q

echo "启动服务..."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload