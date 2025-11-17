#!/bin/bash
# SageMath Web 应用启动脚本

echo "启动 SageMath Web 应用..."
echo "如果系统已安装 SageMath，将自动使用 SageMath"
echo "否则将使用 SymPy 作为后备"
echo ""
echo "应用将在 http://localhost:5000 启动"
echo "按 Ctrl+C 停止应用"
echo ""

# 使用 uv 运行应用
uv run python app.py

