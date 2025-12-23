#!/usr/bin/env bash
set -e

echo "== JINGLE 启动脚本 =="

# 项目根目录（保证从任何地方执行都对）
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

# 检查 .env
if [ ! -f .env ]; then
    echo "❌ 错误: .env 文件不存在"
    echo "请复制 .env.example 为 .env 并填写配置"
    exit 1
fi

# 固定 Python 版本（Homebrew Python 3.11）
PYTHON_BIN="/opt/homebrew/bin/python3.11"

if [ ! -x "$PYTHON_BIN" ]; then
    echo "❌ 未找到 Python 3.11: $PYTHON_BIN"
    exit 1
fi

# 创建虚拟环境（仅首次）
if [ ! -d "venv" ]; then
    echo "🔧 创建虚拟环境 (Python 3.11)..."
    "$PYTHON_BIN" -m venv venv
fi

# 使用 venv 里的 python
VENV_PYTHON="$PROJECT_ROOT/venv/bin/python"

# 升级 pip（仅首次或需要时）
"$VENV_PYTHON" -m pip install --upgrade pip

# 安装依赖（仅当 requirements.txt 变化时建议手动跑）
if [ ! -f "venv/.deps_installed" ]; then
    echo "📦 安装依赖..."
    "$VENV_PYTHON" -m pip install -r requirements.txt
    touch venv/.deps_installed
fi

# 创建日志目录
mkdir -p logs

# 启动程序
echo "🚀 启动监控服务..."
# 使用模块方式运行，避免相对导入问题
exec "$VENV_PYTHON" -m src.main
