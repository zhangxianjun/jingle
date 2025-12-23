"""Telegram Bot客户端"""
from datetime import datetime
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError

from ..utils.config import settings
from ..utils.logger import logger


class TelegramBot:
    """Telegram Bot封装"""
    
    def __init__(self):
        """初始化Telegram Bot"""
        self.bot = Bot(token=settings.telegram_bot_token)
        self.chat_id = settings.telegram_chat_id
        logger.info("Telegram Bot 初始化成功")
    
    async def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """
        发送消息
        
        Args:
            text: 消息内容
            parse_mode: 解析模式（HTML或Markdown）
            
        Returns:
            是否发送成功
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=text,
                parse_mode=parse_mode
            )
            logger.debug(f"Telegram消息发送成功: {text[:50]}...")
            return True
        except TelegramError as e:
            logger.error(f"Telegram消息发送失败: {e}")
            return False
        except Exception as e:
            logger.exception(f"发送Telegram消息时发生异常: {e}")
            return False
    
    async def send_oi_alert(
        self,
        symbol: str,
        current_oi: float,
        previous_oi: float,
        change_percent: float
    ) -> bool:
        """
        发送OI告警
        
        Args:
            symbol: 交易对符号
            current_oi: 当前持仓量
            previous_oi: 之前的持仓量
            change_percent: 变化百分比
            
        Returns:
            是否发送成功
        """
        direction = "📈 上涨" if change_percent > 0 else "📉 下跌"
        emoji = "🚀" if abs(change_percent) > 10 else "⚠️"
        
        message = f"""
{emoji} <b>OI变化告警</b>

交易对: <b>{symbol}</b>
方向: {direction}
变化幅度: <b>{change_percent:+.2f}%</b>

当前OI: {current_oi:,.0f}
之前OI: {previous_oi:,.0f}

时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        """.strip()
        
        return await self.send_message(message)
    
    async def send_price_alert(
        self,
        symbol: str,
        current_price: float,
        previous_price: float,
        change_percent: float
    ) -> bool:
        """
        发送价格告警
        
        Args:
            symbol: 交易对符号
            current_price: 当前价格
            previous_price: 之前的价格
            change_percent: 变化百分比
            
        Returns:
            是否发送成功
        """
        direction = "📈 上涨" if change_percent > 0 else "📉 下跌"
        emoji = "🚀" if abs(change_percent) > 5 else "⚠️"
        
        message = f"""
{emoji} <b>价格变化告警</b>

交易对: <b>{symbol}</b>
方向: {direction}
变化幅度: <b>{change_percent:+.2f}%</b>

当前价格: ${current_price:,.2f}
之前价格: ${previous_price:,.2f}

时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        """.strip()
        
        return await self.send_message(message)
    
    async def send_combined_alert(
        self,
        symbol: str,
        oi_change_percent: Optional[float],
        price_change_percent: Optional[float],
        current_oi: Optional[float] = None,
        oi_value_usd: Optional[float] = None,
        market_cap_ratio: Optional[float] = None,
        price_24h_change: Optional[float] = None
    ) -> bool:
        """
        发送合并告警（包含OI和价格信息）
        
        Args:
            symbol: 交易对符号
            oi_change_percent: OI变化百分比（过去5分钟）
            price_change_percent: 价格变化百分比（过去5分钟）
            current_oi: 当前未平仓合约数量
            oi_value_usd: 未平仓合约价值（美元）
            market_cap_ratio: 未平仓合约/市值比率（%）
            price_24h_change: 24小时价格变化（%）
            
        Returns:
            是否发送成功
        """
        parts = [f"<b>{symbol}</b>"]
        
        # OI变化
        if oi_change_percent is not None:
            oi_direction = "增长" if oi_change_percent > 0 else "减少"
            parts.append(f"币安未平仓合约{oi_direction}{abs(oi_change_percent):.1f}%")
        
        # 价格变化（过去5分钟）
        if price_change_percent is not None:
            price_direction = "上涨" if price_change_percent > 0 else "下跌"
            parts.append(f"过去5分钟价格{price_direction}{abs(price_change_percent):.1f}%")
        
        # 未平仓合约金额
        if oi_value_usd is not None:
            oi_value_million = oi_value_usd / 1_000_000
            parts.append(f"未平仓合约：{oi_value_million:.0f}万美元")
        
        # 未平仓合约/市值比率
        if market_cap_ratio is not None:
            parts.append(f"未平仓合约/市值比率：{market_cap_ratio:.1f}%")
        
        # 24小时价格变化
        if price_24h_change is not None:
            parts.append(f"24小时价格变化：{price_24h_change:+.1f}%")
        
        message = "，".join(parts)
        return await self.send_message(message)
    
    def send_message_sync(self, text: str, parse_mode: str = "HTML") -> bool:
        """
        同步发送消息（用于非async环境）
        
        Args:
            text: 消息内容
            parse_mode: 解析模式
            
        Returns:
            是否发送成功
        """
        import asyncio
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(self.send_message(text, parse_mode))

