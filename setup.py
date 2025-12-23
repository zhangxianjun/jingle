"""安装脚本"""
from setuptools import setup, find_packages

setup(
    name="binance-monitor",
    version="1.0.0",
    description="币安合约 OI + 价格监控系统",
    author="",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "python-binance==1.0.19",
        "python-telegram-bot==20.7",
        "python-dotenv==1.0.0",
        "requests==2.31.0",
        "aiohttp==3.9.1",
        "pandas==2.1.4",
        "numpy==1.26.2",
        "loguru==0.7.2",
        "schedule==1.2.0",
        "APScheduler==3.10.4",
        "pydantic==2.5.2",
        "pydantic-settings==2.1.0",
    ],
    entry_points={
        "console_scripts": [
            "binance-monitor=src.main:main",
        ],
    },
)

