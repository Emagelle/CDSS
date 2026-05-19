#!/bin/bash

echo "==================================="
echo "智能CDSS系统 - DEMO启动脚本"
echo "==================================="
echo

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python，请先安装Python 3.8+"
    exit 1
fi

echo "[1/4] 检查Python版本..."
python3 --version

echo
echo "[2/4] 安装依赖包..."
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo
echo "[3/4] 检查配置..."
if [ ! -f "config/.env" ]; then
    echo "首次运行，创建配置文件..."
    cp config/.env.example config/.env
    echo "请编辑 config/.env 文件配置系统参数"
fi

echo
echo "[4/4] 启动Web服务器..."
echo
echo "==================================="
echo "DEMO系统即将启动..."
echo "请在浏览器中访问: http://localhost:5000"
echo "按 Ctrl+C 停止服务器"
echo "==================================="
echo

cd src
python3 main.py
