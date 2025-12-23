"""币安API客户端"""
from typing import List, Optional, Dict
from binance.client import Client
from binance.exceptions import BinanceAPIException

from .models import OpenInterest, PriceData
from ..utils.config import settings
from ..utils.logger import logger


class BinanceClient:
    """币安API客户端封装"""
    
    def __init__(self):
        """初始化币安客户端"""
        self.client = Client(
            api_key=settings.binance_api_key,
            api_secret=settings.binance_secret_key,
            testnet=settings.binance_testnet
        )
        logger.info(f"币安客户端初始化成功 (测试网: {settings.binance_testnet})")
    
    def get_open_interest(self, symbol: str) -> Optional[OpenInterest]:
        """
        获取合约持仓量
        
        Args:
            symbol: 交易对符号（如 BTCUSDT）
            
        Returns:
            OpenInterest对象，如果失败则返回None
        """
        try:
            # 使用期货API获取持仓量
            response = self.client.futures_open_interest(symbol=symbol)
            return OpenInterest.from_api_data(response, symbol)
        except BinanceAPIException as e:
            logger.error(f"获取 {symbol} 持仓量失败: {e}")
            return None
        except Exception as e:
            logger.exception(f"获取 {symbol} 持仓量时发生异常: {e}")
            return None
    
    def get_current_price(self, symbol: str) -> Optional[PriceData]:
        """
        获取当前价格
        
        Args:
            symbol: 交易对符号（如 BTCUSDT）
            
        Returns:
            PriceData对象，如果失败则返回None
        """
        try:
            # 使用期货API获取价格
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            price = ticker.get("price")
            if price:
                return PriceData.from_api_data(symbol, price)
            return None
        except BinanceAPIException as e:
            logger.error(f"获取 {symbol} 价格失败: {e}")
            return None
        except Exception as e:
            logger.exception(f"获取 {symbol} 价格时发生异常: {e}")
            return None
    
    def get_all_open_interest(self, symbols: List[str]) -> Dict[str, OpenInterest]:
        """
        批量获取持仓量
        
        Args:
            symbols: 交易对列表
            
        Returns:
            字典，key为symbol，value为OpenInterest对象
        """
        result = {}
        for symbol in symbols:
            oi = self.get_open_interest(symbol)
            if oi:
                result[symbol] = oi
        return result
    
    def get_all_prices(self, symbols: List[str]) -> Dict[str, PriceData]:
        """
        批量获取价格
        
        Args:
            symbols: 交易对列表
            
        Returns:
            字典，key为symbol，value为PriceData对象
        """
        result = {}
        for symbol in symbols:
            price = self.get_current_price(symbol)
            if price:
                result[symbol] = price
        return result
    
    def get_all_futures_symbols(self) -> List[str]:
        """
        获取所有合约交易对
        
        Returns:
            交易对符号列表
        """
        try:
            exchange_info = self.client.futures_exchange_info()
            symbols = [
                symbol_info["symbol"]
                for symbol_info in exchange_info.get("symbols", [])
                if symbol_info.get("status") == "TRADING"  # 只获取正在交易的合约
            ]
            logger.info(f"获取到 {len(symbols)} 个合约交易对")
            return symbols
        except BinanceAPIException as e:
            logger.error(f"获取合约交易对列表失败: {e}")
            return []
        except Exception as e:
            logger.exception(f"获取合约交易对列表时发生异常: {e}")
            return []
    
    def get_24h_ticker(self, symbol: str) -> Optional[Dict]:
        """
        获取24小时价格统计信息
        
        Args:
            symbol: 交易对符号
            
        Returns:
            包含24小时价格变化的字典，如果失败则返回None
        """
        try:
            ticker = self.client.futures_24hr_ticker(symbol=symbol)
            return {
                "symbol": ticker.get("symbol"),
                "price_change_percent": float(ticker.get("priceChangePercent", 0)),
                "last_price": float(ticker.get("lastPrice", 0)),
                "volume": float(ticker.get("volume", 0)),
                "quote_volume": float(ticker.get("quoteVolume", 0)),  # 24小时成交额（USDT）
            }
        except BinanceAPIException as e:
            logger.error(f"获取 {symbol} 24小时统计失败: {e}")
            return None
        except Exception as e:
            logger.exception(f"获取 {symbol} 24小时统计时发生异常: {e}")
            return None
    
    def get_market_cap_ratio(self, symbol: str, oi_value: float) -> Optional[float]:
        """
        计算未平仓合约/市值比率
        
        Args:
            symbol: 交易对符号
            oi_value: 未平仓合约价值（USDT）
            
        Returns:
            比率（百分比），如果失败则返回None
        """
        try:
            ticker = self.client.futures_24hr_ticker(symbol=symbol)
            quote_volume = float(ticker.get("quoteVolume", 0))  # 24小时成交额
            
            # 市值估算：使用24小时成交额作为参考
            # 实际市值可能需要从其他API获取，这里使用成交额作为近似值
            if quote_volume > 0:
                ratio = (oi_value / quote_volume) * 100
                return ratio
            return None
        except BinanceAPIException as e:
            logger.error(f"计算 {symbol} 市值比率失败: {e}")
            return None
        except Exception as e:
            logger.exception(f"计算 {symbol} 市值比率时发生异常: {e}")
            return None

