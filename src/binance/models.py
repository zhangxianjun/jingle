"""币安数据模型"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class OpenInterest:
    """持仓量数据"""
    symbol: str
    open_interest: float
    sum_open_interest: float
    sum_open_interest_value: float
    timestamp: datetime
    
    @classmethod
    def from_api_data(cls, data: dict, symbol: str) -> "OpenInterest":
        """从API数据创建对象"""
        return cls(
            symbol=symbol,
            open_interest=float(data.get("openInterest", 0)),
            sum_open_interest=float(data.get("sumOpenInterest", 0)),
            sum_open_interest_value=float(data.get("sumOpenInterestValue", 0)),
            timestamp=datetime.fromtimestamp(data.get("time", 0) / 1000)
        )


@dataclass
class PriceData:
    """价格数据"""
    symbol: str
    price: float
    timestamp: datetime
    
    @classmethod
    def from_api_data(cls, symbol: str, price: str, timestamp: Optional[datetime] = None) -> "PriceData":
        """从API数据创建对象"""
        return cls(
            symbol=symbol,
            price=float(price),
            timestamp=timestamp or datetime.now()
        )


@dataclass
class PriceChange:
    """价格变化"""
    symbol: str
    current_price: float
    previous_price: float
    change_percent: float
    timestamp: datetime
    
    @property
    def is_positive(self) -> bool:
        """是否上涨"""
        return self.change_percent > 0

