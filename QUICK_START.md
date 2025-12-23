# 快速开始指南

## 前置准备

1. **币安API密钥**
   - 登录币安官网，进入API管理
   - 创建API密钥（需要有合约交易权限）
   - 记录API Key和Secret Key

2. **Telegram Bot Token**
   - 在Telegram中搜索 `@BotFather`
   - 发送 `/newbot` 创建新Bot
   - 记录Bot Token（格式如：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`）

3. **Telegram Chat ID**
   - 在Telegram中搜索 `@userinfobot`
   - 发送任意消息，获取你的Chat ID
   - 记录Chat ID（纯数字）

## 安装步骤

### 方式一：本地运行

```bash
# 1. 复制环境变量文件
cp env.example .env

# 2. 编辑 .env 文件，填入你的配置
# - BINANCE_API_KEY: 你的币安API Key
# - BINANCE_SECRET_KEY: 你的币安Secret Key
# - TELEGRAM_BOT_TOKEN: 你的Telegram Bot Token
# - TELEGRAM_CHAT_ID: 你的Telegram Chat ID
# - SYMBOLS: 要监控的交易对（如：BTCUSDT,ETHUSDT）

# 3. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 运行程序
# 方式一：使用模块方式运行（推荐）
python -m src.main

# 方式二：使用根目录入口脚本
python main.py

# 方式三：使用启动脚本
./run.sh
```

### 方式二：使用启动脚本

```bash
# 1. 复制环境变量文件
cp env.example .env

# 2. 编辑 .env 文件，填入你的配置

# 3. 运行启动脚本（会自动创建虚拟环境和安装依赖）
./run.sh
```

### 方式三：Docker部署

```bash
# 1. 复制环境变量文件
cp env.example .env

# 2. 编辑 .env 文件，填入你的配置

# 3. 使用docker-compose启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 配置说明

### 必需配置

| 变量 | 说明 | 示例 |
|------|------|------|
| BINANCE_API_KEY | 币安API密钥 | `abc123...` |
| BINANCE_SECRET_KEY | 币安API密钥 | `def456...` |
| TELEGRAM_BOT_TOKEN | Telegram Bot Token | `123456789:ABC...` |
| TELEGRAM_CHAT_ID | Telegram Chat ID | `123456789` |
| SYMBOLS | 监控的交易对 | `BTCUSDT,ETHUSDT` |

### 可选配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| MONITOR_INTERVAL | 监控间隔（秒） | 60 |
| OI_CHANGE_THRESHOLD | OI变化阈值（%） | 5.0 |
| PRICE_CHANGE_THRESHOLD | 价格变化阈值（%） | 3.0 |
| OI_ALERT_COOLDOWN | OI告警冷却时间（秒） | 300 |
| PRICE_ALERT_COOLDOWN | 价格告警冷却时间（秒） | 300 |
| LOG_LEVEL | 日志级别 | INFO |

## 监控逻辑

1. **OI监控**
   - 每隔配置的时间间隔获取一次持仓量
   - 与上一次的持仓量对比，计算变化百分比
   - 如果变化超过阈值，发送Telegram告警

2. **价格监控**
   - 每隔配置的时间间隔获取一次价格
   - 与上一次的价格对比，计算变化百分比
   - 如果变化超过阈值，发送Telegram告警

3. **告警冷却**
   - 每个交易对的告警有独立的冷却时间
   - 在冷却时间内不会重复发送相同类型的告警
   - 避免频繁告警骚扰

## 告警消息示例

### OI变化告警
```
🚀 OI变化告警

交易对: BTCUSDT
方向: 📈 上涨
变化幅度: +7.50%

当前OI: 1,234,567
之前OI: 1,148,667

时间: 2024-01-01 12:00:00
```

### 价格变化告警
```
⚠️ 价格变化告警

交易对: ETHUSDT
方向: 📉 下跌
变化幅度: -4.20%

当前价格: $2,450.50
之前价格: $2,558.30

时间: 2024-01-01 12:00:00
```

## 常见问题

### 1. 无法获取币安数据
- 检查API密钥是否正确
- 检查网络连接是否正常
- 检查币安API是否有权限限制

### 2. Telegram消息发送失败
- 检查Bot Token是否正确
- 检查Chat ID是否正确
- 确认已经向Bot发送过消息（/start）

### 3. 程序运行一段时间后停止
- 检查日志文件（logs/monitor.log）
- 可能是网络问题或API限制
- 建议使用Docker部署并配置自动重启

## 日志查看

```bash
# 查看实时日志
tail -f logs/monitor.log

# 查看最近100行日志
tail -n 100 logs/monitor.log

# Docker方式查看日志
docker-compose logs -f binance-monitor
```

## 停止程序

- **本地运行**: 按 `Ctrl+C`
- **Docker运行**: `docker-compose down`

