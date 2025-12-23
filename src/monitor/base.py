"""监控基类"""
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List
from ..utils.logger import logger


@dataclass
class DataPoint:
    """数据点（带时间戳）"""
    value: float
    timestamp: datetime


class BaseMonitor(ABC):
    """监控基类"""
    
    def __init__(self, cooldown_seconds: int = 300, time_window_minutes: int = 5):
        """
        初始化监控器
        
        Args:
            cooldown_seconds: 告警冷却时间（秒）
            time_window_minutes: 时间窗口（分钟），用于计算变化百分比
        """
        self.cooldown_seconds = cooldown_seconds
        self.time_window_minutes = time_window_minutes
        self.last_alert_time: Dict[str, datetime] = {}
        # 使用deque存储带时间戳的历史数据，每个symbol对应一个deque
        self.history_data: Dict[str, deque] = {}
    
    def _can_send_alert(self, symbol: str) -> bool:
        """
        检查是否可以发送告警（冷却时间检查）
        
        Args:
            symbol: 交易对符号
            
        Returns:
            是否可以发送告警
        """
        if symbol not in self.last_alert_time:
            return True
        
        last_alert = self.last_alert_time[symbol]
        elapsed = (datetime.now() - last_alert).total_seconds()
        
        return elapsed >= self.cooldown_seconds
    
    def _update_alert_time(self, symbol: str):
        """更新告警时间"""
        self.last_alert_time[symbol] = datetime.now()
    
    def _add_data_point(self, symbol: str, value: float, timestamp: Optional[datetime] = None):
        """
        添加数据点
        
        Args:
            symbol: 交易对符号
            value: 数据值
            timestamp: 时间戳，如果为None则使用当前时间
        """
        if symbol not in self.history_data:
            self.history_data[symbol] = deque(maxlen=1000)  # 限制最大长度
        
        if timestamp is None:
            timestamp = datetime.now()
        
        self.history_data[symbol].append(DataPoint(value=value, timestamp=timestamp))
        
        # 清理超过时间窗口的数据（保留至少2倍时间窗口的数据用于计算）
        cutoff_time = timestamp - timedelta(minutes=self.time_window_minutes * 2)
        while (self.history_data[symbol] and 
               self.history_data[symbol][0].timestamp < cutoff_time):
            self.history_data[symbol].popleft()
    
    def _get_data_before_minutes(self, symbol: str, minutes: int) -> Optional[DataPoint]:
        """
        获取指定分钟数之前的数据点
        
        Args:
            symbol: 交易对符号
            minutes: 分钟数
            
        Returns:
            数据点，如果不存在则返回None
        """
        if symbol not in self.history_data or not self.history_data[symbol]:
            return None
        
        target_time = datetime.now() - timedelta(minutes=minutes)
        
        # 找到最接近目标时间的数据点
        closest_point = None
        min_diff = float('inf')
        
        for point in self.history_data[symbol]:
            diff = abs((point.timestamp - target_time).total_seconds())
            if diff < min_diff:
                min_diff = diff
                closest_point = point
            # 如果时间已经超过目标时间，可以提前退出（因为数据是按时间顺序的）
            if point.timestamp > target_time:
                break
        
        # 如果找到的数据点时间差在合理范围内（±2分钟），返回它
        if closest_point and min_diff <= 120:  # 2分钟容差
            return closest_point
        
        return None
    
    def _get_latest_data(self, symbol: str) -> Optional[DataPoint]:
        """
        获取最新的数据点
        
        Args:
            symbol: 交易对符号
            
        Returns:
            最新的数据点，如果不存在则返回None
        """
        if symbol not in self.history_data or not self.history_data[symbol]:
            return None
        return self.history_data[symbol][-1]
    
    @abstractmethod
    async def check(self, symbol: str) -> bool:
        """
        检查监控条件（需要子类实现）
        
        Args:
            symbol: 交易对符号
            
        Returns:
            是否触发告警
        """
        pass
    
    async def monitor(self, symbols: List[str]) -> Dict[str, bool]:
        """
        监控多个交易对
        
        Args:
            symbols: 交易对列表
            
        Returns:
            字典，key为symbol，value为是否触发告警
        """
        results = {}
        for symbol in symbols:
            try:
                results[symbol] = await self.check(symbol)
            except Exception as e:
                logger.exception(f"监控 {symbol} 时发生异常: {e}")
                results[symbol] = False
        return results

