"""配置管理模块"""
import os
from typing import List
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

try:
    from pydantic_settings import BaseSettings
except ImportError:
    # 兼容旧版本的pydantic
    from pydantic import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 币安API配置
    binance_api_key: str = ""
    binance_secret_key: str = ""
    binance_testnet: bool = False
    
    # Telegram配置
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    
    # 监控配置
    monitor_interval: int = 60
    symbols: str = ""
    
    # OI监控配置
    oi_change_threshold: float = 5.0
    oi_alert_cooldown: int = 300
    
    # 价格监控配置
    price_change_threshold: float = 5.0
    price_alert_cooldown: int = 300
    
    # 是否自动获取所有合约币对
    auto_fetch_symbols: bool = True
    
    # 日志配置
    log_level: str = "INFO"
    log_file_path: str = "logs/monitor.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        
    @property
    def symbol_list(self) -> List[str]:
        """获取交易对列表"""
        if self.auto_fetch_symbols and not self.symbols:
            # 如果启用自动获取且未配置symbols，返回空列表，由主程序自动获取
            return []
        return [s.strip().upper() for s in self.symbols.split(",") if s.strip()]
    
    def validate(self):
        """验证配置"""
        errors = []
        if not self.binance_api_key:
            errors.append("BINANCE_API_KEY 未设置")
        if not self.binance_secret_key:
            errors.append("BINANCE_SECRET_KEY 未设置")
        if not self.telegram_bot_token:
            errors.append("TELEGRAM_BOT_TOKEN 未设置")
        if not self.telegram_chat_id:
            errors.append("TELEGRAM_CHAT_ID 未设置")
        if not self.auto_fetch_symbols and not self.symbols:
            errors.append("SYMBOLS 未设置（如果未启用自动获取）")
        
        if errors:
            raise ValueError(f"配置验证失败: {', '.join(errors)}")


# 全局配置实例
settings = Settings()
settings.validate()

