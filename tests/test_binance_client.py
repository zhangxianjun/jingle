"""币安客户端测试"""
import pytest
from unittest.mock import Mock, patch
from src.binance.client import BinanceClient
from src.binance.models import OpenInterest, PriceData


class TestBinanceClient:
    """币安客户端测试类"""
    
    @pytest.fixture
    def client(self):
        """创建客户端实例"""
        with patch('src.binance.client.Client'):
            return BinanceClient()
    
    def test_get_open_interest_success(self, client):
        """测试成功获取OI"""
        mock_response = {
            "openInterest": "1000.5",
            "sumOpenInterest": "5000.0",
            "sumOpenInterestValue": "100000.0",
            "time": 1609459200000
        }
        client.client.futures_open_interest = Mock(return_value=mock_response)
        
        result = client.get_open_interest("BTCUSDT")
        
        assert result is not None
        assert isinstance(result, OpenInterest)
        assert result.symbol == "BTCUSDT"
        assert result.open_interest == 1000.5
    
    def test_get_current_price_success(self, client):
        """测试成功获取价格"""
        mock_response = {"price": "50000.5"}
        client.client.futures_symbol_ticker = Mock(return_value=mock_response)
        
        result = client.get_current_price("BTCUSDT")
        
        assert result is not None
        assert isinstance(result, PriceData)
        assert result.symbol == "BTCUSDT"
        assert result.price == 50000.5

