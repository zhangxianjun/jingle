"""价格监控模块"""
from typing import Optional
from dataclasses import dataclass
from ..binance.client import BinanceClient
from ..binance.models import PriceData
from ..telegram.bot import TelegramBot
from ..utils.config import settings
from ..utils.logger import logger
from .base import BaseMonitor


@dataclass
class PriceAlertInfo:
    """价格告警信息"""
    symbol: str
    triggered: bool
    change_percent: Optional[float] = None
    current_price: Optional[float] = None
    previous_price: Optional[float] = None
    price_24h_change: Optional[float] = None


class PriceMonitor(BaseMonitor):
    """价格监控器"""
    
    def __init__(self):
        """初始化价格监控器"""
        super().__init__(cooldown_seconds=settings.price_alert_cooldown)
        self.binance_client = BinanceClient()
        self.telegram_bot = TelegramBot()
        self.threshold = settings.price_change_threshold
        logger.info(f"价格监控器初始化完成，阈值: {self.threshold}%")
    
    async def check(self, symbol: str) -> bool:
        """
        检查价格变化（过去5分钟）
        
        Args:
            symbol: 交易对符号
            
        Returns:
            是否触发告警
        """
        # 获取当前价格
        current_price_data = self.binance_client.get_current_price(symbol)
        if not current_price_data:
            logger.warning(f"无法获取 {symbol} 的价格数据")
            return False
        
        current_price = current_price_data.price
        current_timestamp = current_price_data.timestamp
        
        # 添加当前数据点
        self._add_data_point(symbol, current_price, current_timestamp)
        
        # 获取5分钟前的数据
        data_5min_ago = self._get_data_before_minutes(symbol, self.time_window_minutes)
        
        if not data_5min_ago:
            logger.debug(f"{symbol} 暂无5分钟前的价格数据，等待数据积累")
            return False
        
        previous_price = data_5min_ago.value
        
        # 计算变化百分比
        if previous_price == 0:
            logger.warning(f"{symbol} 5分钟前价格为0，跳过检查")
            return False
        
        change_percent = ((current_price - previous_price) / previous_price) * 100
        
        logger.debug(
            f"{symbol} 价格 (5分钟): ${previous_price:,.2f} -> ${current_price:,.2f} "
            f"(变化: {change_percent:+.2f}%)"
        )
        
        # 检查是否超过阈值
        if abs(change_percent) >= self.threshold:
            # 检查冷却时间
            if not self._can_send_alert(symbol):
                logger.debug(f"{symbol} 价格告警在冷却时间内，跳过")
                return False
            
            # 发送告警
            logger.warning(
                f"{symbol} 价格变化超过阈值 (过去5分钟): {change_percent:+.2f}% "
                f"(${previous_price:,.2f} -> ${current_price:,.2f})"
            )
            
            success = await self.telegram_bot.send_price_alert(
                symbol=symbol,
                current_price=current_price,
                previous_price=previous_price,
                change_percent=change_percent
            )
            
            if success:
                self._update_alert_time(symbol)
                return True
        
        return False
    
    async def get_alert_info(self, symbol: str, send_alert: bool = False) -> PriceAlertInfo:
        """
        获取价格告警信息（不发送告警）
        
        Args:
            symbol: 交易对符号
            send_alert: 是否发送告警
            
        Returns:
            PriceAlertInfo对象
        """
        # 获取当前价格
        current_price_data = self.binance_client.get_current_price(symbol)
        if not current_price_data:
            return PriceAlertInfo(symbol=symbol, triggered=False)
        
        current_price = current_price_data.price
        current_timestamp = current_price_data.timestamp
        
        # 获取24小时价格变化
        ticker_24h = self.binance_client.get_24h_ticker(symbol)
        price_24h_change = ticker_24h.get("price_change_percent") if ticker_24h else None
        
        # 添加当前数据点
        self._add_data_point(symbol, current_price, current_timestamp)
        
        # 获取5分钟前的数据
        data_5min_ago = self._get_data_before_minutes(symbol, self.time_window_minutes)
        
        if not data_5min_ago:
            return PriceAlertInfo(
                symbol=symbol,
                triggered=False,
                price_24h_change=price_24h_change
            )
        
        previous_price = data_5min_ago.value
        
        # 计算变化百分比
        if previous_price == 0:
            return PriceAlertInfo(
                symbol=symbol,
                triggered=False,
                price_24h_change=price_24h_change
            )
        
        change_percent = ((current_price - previous_price) / previous_price) * 100
        
        # 检查是否超过阈值
        if abs(change_percent) >= self.threshold:
            if send_alert and self._can_send_alert(symbol):
                success = await self.telegram_bot.send_price_alert(
                    symbol=symbol,
                    current_price=current_price,
                    previous_price=previous_price,
                    change_percent=change_percent
                )
                if success:
                    self._update_alert_time(symbol)
            
            return PriceAlertInfo(
                symbol=symbol,
                triggered=True,
                change_percent=change_percent,
                current_price=current_price,
                previous_price=previous_price,
                price_24h_change=price_24h_change
            )
        
        return PriceAlertInfo(
            symbol=symbol,
            triggered=False,
            change_percent=change_percent,
            current_price=current_price,
            previous_price=previous_price,
            price_24h_change=price_24h_change
        )

