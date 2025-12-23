"""日志配置模块"""
import sys
from pathlib import Path
from loguru import logger
from .config import settings

# 确保日志目录存在
log_path = Path(settings.log_file_path)
log_path.parent.mkdir(parents=True, exist_ok=True)

# 移除默认处理器
logger.remove()

# 添加控制台处理器
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log_level,
    colorize=True
)

# 添加文件处理器
logger.add(
    settings.log_file_path,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level=settings.log_level,
    rotation="100 MB",
    retention="7 days",
    compression="zip",
    encoding="utf-8"
)

__all__ = ["logger"]

