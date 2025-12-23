"""OI（持仓量）监控模块"""
from typing import Optional, Dict
from dataclasses import dataclass
from ..binance.client import BinanceClient
from ..binance.models import OpenInterest
from ..telegram.bot import TelegramBot
from ..utils.config import settings
from ..utils.logger import logger
from .base import BaseMonitor


@dataclass
class OIAlertInfo:
    """OI告警信息"""
    symbol: str
    triggered: bool
    change_percent: Optional[float] = None
    current_oi: Optional[float] = None
    previous_oi: Optional[float] = None
    oi_value_usd: Optional[float] = None


class OIMonitor(BaseMonitor):
    """OI监控器"""
    
    def __init__(self):
        """初始化OI监控器"""
        super().__init__(cooldown_seconds=settings.oi_alert_cooldown)
        self.binance_client = BinanceClient()
        self.telegram_bot = TelegramBot()
        self.threshold = settings.oi_change_threshold
        logger.info(f"OI监控器初始化完成，阈值: {self.threshold}%")
    
    async def check(self, symbol: str) -> bool:
        """
        检查OI变化（过去5分钟）
        
        Args:
            symbol: 交易对符号
            
        Returns:
            是否触发告警
        """
        # 获取当前OI
        current_oi_data = self.binance_client.get_open_interest(symbol)
        if not current_oi_data:
            logger.warning(f"无法获取 {symbol} 的OI数据")
            return False
        
        current_oi = current_oi_data.open_interest
        current_timestamp = current_oi_data.timestamp
        
        # 添加当前数据点
        self._add_data_point(symbol, current_oi, current_timestamp)
        
        # 获取5分钟前的数据
        data_5min_ago = self._get_data_before_minutes(symbol, self.time_window_minutes)
        
        if not data_5min_ago:
            logger.debug(f"{symbol} 暂无5分钟前的OI数据，等待数据积累")
            return False
        
        previous_oi = data_5min_ago.value
        
        # 计算变化百分比
        if previous_oi == 0:
            logger.warning(f"{symbol} 5分钟前OI为0，跳过检查")
            return False
        
        change_percent = ((current_oi - previous_oi) / previous_oi) * 100
        
        logger.debug(
            f"{symbol} OI (5分钟): {previous_oi:,.0f} -> {current_oi:,.0f} "
            f"(变化: {change_percent:+.2f}%)"
        )
        
        # 检查是否超过阈值
        if abs(change_percent) >= self.threshold:
            # 检查冷却时间
            if not self._can_send_alert(symbol):
                logger.debug(f"{symbol} OI告警在冷却时间内，跳过")
                return False
            
            # 发送告警
            logger.warning(
                f"{symbol} OI变化超过阈值 (过去5分钟): {change_percent:+.2f}% "
                f"({previous_oi:,.0f} -> {current_oi:,.0f})"
            )
            
            success = await self.telegram_bot.send_oi_alert(
                symbol=symbol,
                current_oi=current_oi,
                previous_oi=previous_oi,
                change_percent=change_percent
            )
            
            if success:
                self._update_alert_time(symbol)
                return True
        
        return False
    
    async def get_alert_info(self, symbol: str, send_alert: bool = False) -> OIAlertInfo:
        """
        获取OI告警信息（不发送告警）
        
        Args:
            symbol: 交易对符号
            send_alert: 是否发送告警
            
        Returns:
            OIAlertInfo对象
        """
        # 获取当前OI
        current_oi_data = self.binance_client.get_open_interest(symbol)
        if not current_oi_data:
            return OIAlertInfo(symbol=symbol, triggered=False)
        
        current_oi = current_oi_data.open_interest
        current_timestamp = current_oi_data.timestamp
        oi_value_usd = current_oi_data.sum_open_interest_value
        
        # 添加当前数据点
        self._add_data_point(symbol, current_oi, current_timestamp)
        
        # 获取5分钟前的数据
        data_5min_ago = self._get_data_before_minutes(symbol, self.time_window_minutes)
        
        if not data_5min_ago:
            return OIAlertInfo(symbol=symbol, triggered=False)
        
        previous_oi = data_5min_ago.value
        
        # 计算变化百分比
        if previous_oi == 0:
            return OIAlertInfo(symbol=symbol, triggered=False)
        
        change_percent = ((current_oi - previous_oi) / previous_oi) * 100
        
        # 检查是否超过阈值
        if abs(change_percent) >= self.threshold:
            if send_alert and self._can_send_alert(symbol):
                success = await self.telegram_bot.send_oi_alert(
                    symbol=symbol,
                    current_oi=current_oi,
                    previous_oi=previous_oi,
                    change_percent=change_percent
                )
                if success:
                    self._update_alert_time(symbol)
            
            return OIAlertInfo(
                symbol=symbol,
                triggered=True,
                change_percent=change_percent,
                current_oi=current_oi,
                previous_oi=previous_oi,
                oi_value_usd=oi_value_usd
            )
        
        return OIAlertInfo(
            symbol=symbol,
            triggered=False,
            change_percent=change_percent,
            current_oi=current_oi,
            previous_oi=previous_oi,
            oi_value_usd=oi_value_usd
        )

