#!/usr/bin/env python3
"""项目根目录入口脚本"""
import sys
import os

# 将项目根目录添加到 Python 路径
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入并运行主程序
from src.main import main

if __name__ == "__main__":
    main()

