"""主程序入口"""
import asyncio
import os
import signal
import sys
from datetime import datetime
from typing import List
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .binance.client import BinanceClient
from .monitor.oi_monitor import OIMonitor
from .monitor.price_monitor import PriceMonitor
from .telegram.bot import TelegramBot
from .utils.config import settings
from .utils.logger import logger

class MonitorService:
    """监控服务"""
    
    def __init__(self):
        """初始化监控服务"""
        self.binance_client = BinanceClient()
        self.oi_monitor = OIMonitor()
        self.price_monitor = PriceMonitor()
        self.telegram_bot = TelegramBot()
        self.scheduler = AsyncIOScheduler()
        self.running = False
        self.symbols = []
        logger.info("监控服务初始化完成")
    
    async def _get_symbols(self) -> List[str]:
        """获取要监控的交易对列表"""
        if settings.auto_fetch_symbols:
            # 自动获取所有合约币对
            symbols = self.binance_client.get_all_futures_symbols()
            if symbols:
                self.symbols = symbols
                return symbols
            else:
                # 如果获取失败，使用配置的symbols
                logger.warning("自动获取币对失败，使用配置的币对列表")
                return settings.symbol_list
        else:
            # 使用配置的币对列表
            return settings.symbol_list
    
    async def run_monitor_cycle(self):
        """运行一个监控周期"""
        if not self.running:
            return
        
        logger.info(f"开始监控周期 - 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 获取要监控的交易对
        symbols = await self._get_symbols()
        if not symbols:
            logger.error("未配置监控的交易对")
            return
        
        logger.info(f"监控交易对数量: {len(symbols)}")
        
        # 并发获取所有币对的告警信息
        tasks = []
        for symbol in symbols:
            oi_task = self.oi_monitor.get_alert_info(symbol, send_alert=False)
            price_task = self.price_monitor.get_alert_info(symbol, send_alert=False)
            tasks.append(asyncio.create_task(
                asyncio.gather(oi_task, price_task, return_exceptions=True)
            ))
        
        # 执行所有监控任务
        results = []
        task_results = await asyncio.gather(*tasks)
        for i, (result, symbol) in enumerate(zip(task_results, symbols)):
            try:
                if isinstance(result, Exception):
                    raise result
                oi_info, price_info = result
                results.append((symbol, oi_info, price_info))
            except Exception as e:
                logger.exception(f"监控 {symbol} 时发生异常: {e}")
        
        # 处理告警
        oi_alerts = []
        price_alerts = []
        combined_alerts = []
        
        for symbol, oi_info, price_info in results:
            oi_triggered = oi_info.triggered
            price_triggered = price_info.triggered
            
            # 如果OI和价格都触发，发送合并告警
            if oi_triggered and price_triggered:
                # 检查冷却时间（只要有一个不在冷却时间内就可以发送）
                can_send = (self.oi_monitor._can_send_alert(symbol) or 
                           self.price_monitor._can_send_alert(symbol))
                
                if can_send:
                    # 获取市值比率
                    market_cap_ratio = None
                    if oi_info.oi_value_usd:
                        market_cap_ratio = self.binance_client.get_market_cap_ratio(
                            symbol, oi_info.oi_value_usd
                        )
                    
                    # 发送合并告警
                    success = await self.telegram_bot.send_combined_alert(
                        symbol=symbol,
                        oi_change_percent=oi_info.change_percent,
                        price_change_percent=price_info.change_percent,
                        current_oi=oi_info.current_oi,
                        oi_value_usd=oi_info.oi_value_usd,
                        market_cap_ratio=market_cap_ratio,
                        price_24h_change=price_info.price_24h_change
                    )
                    
                    if success:
                        # 更新两个监控器的告警时间
                        self.oi_monitor._update_alert_time(symbol)
                        self.price_monitor._update_alert_time(symbol)
                        combined_alerts.append(symbol)
            elif oi_triggered:
                # 只OI触发，发送单独告警
                if self.oi_monitor._can_send_alert(symbol):
                    success = await self.oi_monitor.telegram_bot.send_oi_alert(
                        symbol=symbol,
                        current_oi=oi_info.current_oi,
                        previous_oi=oi_info.previous_oi,
                        change_percent=oi_info.change_percent
                    )
                    if success:
                        self.oi_monitor._update_alert_time(symbol)
                        oi_alerts.append(symbol)
            elif price_triggered:
                # 只价格触发，发送单独告警
                if self.price_monitor._can_send_alert(symbol):
                    success = await self.price_monitor.telegram_bot.send_price_alert(
                        symbol=symbol,
                        current_price=price_info.current_price,
                        previous_price=price_info.previous_price,
                        change_percent=price_info.change_percent
                    )
                    if success:
                        self.price_monitor._update_alert_time(symbol)
                        price_alerts.append(symbol)
        
        # 记录结果
        if combined_alerts:
            logger.info(f"合并告警触发: {', '.join(combined_alerts)}")
        if oi_alerts:
            logger.info(f"OI告警触发: {', '.join(oi_alerts)}")
        if price_alerts:
            logger.info(f"价格告警触发: {', '.join(price_alerts)}")
        
        logger.info("监控周期完成")
    
    def start(self):
        """启动监控服务"""
        if self.running:
            logger.warning("监控服务已在运行")
            return
        
        self.running = True
        
        # 添加定时任务（立即执行一次，然后按间隔执行）
        self.scheduler.add_job(
            self.run_monitor_cycle,
            'interval',
            seconds=settings.monitor_interval,
            id='monitor_job',
            replace_existing=True,
            next_run_time=None  # 立即执行
        )
        
        # 启动调度器
        self.scheduler.start()
        symbol_count = len(settings.symbol_list) if not settings.auto_fetch_symbols else "自动获取"
        logger.info(
            f"监控服务已启动，监控间隔: {settings.monitor_interval}秒，"
            f"交易对: {symbol_count}"
        )
    
    def stop(self):
        """停止监控服务"""
        if not self.running:
            return
        
        self.running = False
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
        logger.info("监控服务已停止")
    
    def run(self):
        """运行服务（阻塞）"""
        # 注册信号处理
        def signal_handler(sig, frame):
            logger.info("接收到停止信号，正在关闭...")
            self.stop()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            self.start()
            # 保持运行
            asyncio.get_event_loop().run_forever()
        except KeyboardInterrupt:
            logger.info("接收到键盘中断，正在关闭...")
            self.stop()
        except Exception as e:
            logger.exception(f"监控服务运行异常: {e}")
            self.stop()
            raise


async def main_async():
    """异步主函数"""
    service = MonitorService()
    service.start()
    
    try:
        # 保持运行
        while service.running:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("接收到键盘中断，正在关闭...")
        service.stop()


def main():
    """主函数入口"""
    logger.info("币安合约 OI + 价格监控系统启动")
    try:
        # 创建事件循环并运行
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        service = MonitorService()
        service.start()
        
        # 保持运行
        try:
            loop.run_forever()
        except KeyboardInterrupt:
            logger.info("接收到键盘中断，正在关闭...")
        finally:
            service.stop()
            loop.close()
            
    except Exception as e:
        logger.exception(f"程序异常退出: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

