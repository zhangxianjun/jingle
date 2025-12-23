# 币安合约 OI + 价格监控系统

一个模块化的Python监控系统，用于监控币安合约的持仓量（Open Interest）和价格变化，并通过Telegram发送告警。

## 功能

- 🔍 **监控合约**：实时监控合约变化
* 获取币安所有合约币对
* 监控所有合约币对过去5分钟未平仓合约增长或减少5%以上
* 监控所有合约币对过去5分钟价格增长或减少5%以上

- 📱 **Telegram告警**：支持通过Telegram Bot发送告警消息
* 监控输出内容 NIGHTUSDT 币安未平仓合约增长5.5%，过去5分钟价格下跌6.4%，未平仓合约：2690万美元，未平仓合约/市值比率：1.8%，24小时价格变化：-18.9%

## 特性
- 🏗️ **模块化设计**：代码结构清晰，易于扩展和维护
- 🚀 **可部署**：支持Docker部署，开箱即用
- ⚙️ **可配置**：通过环境变量灵活配置各项参数

## 项目结构

```
jingle/
├── src/
│   ├── binance/           # 币安API客户端模块
│   │   ├── __init__.py
│   │   ├── client.py      # 币安API客户端
│   │   └── models.py      # 数据模型
│   ├── monitor/           # 监控模块
│   │   ├── __init__.py
│   │   ├── oi_monitor.py  # OI监控
│   │   ├── price_monitor.py  # 价格监控
│   │   └── base.py        # 监控基类
│   ├── telegram/          # Telegram告警模块
│   │   ├── __init__.py
│   │   └── bot.py         # Telegram Bot客户端
│   ├── utils/             # 工具函数
│   │   ├── __init__.py
│   │   ├── config.py      # 配置管理
│   │   └── logger.py      # 日志配置
│   └── main.py            # 主程序入口
├── config/                # 配置文件目录
├── logs/                  # 日志文件目录
├── tests/                 # 测试文件
├── .env.example           # 环境变量示例
├── requirements.txt       # Python依赖
├── Dockerfile             # Docker镜像构建文件
├── docker-compose.yml     # Docker Compose配置
└── README.md              # 项目文档
```

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd jingle

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置设置

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，填入你的配置信息
# - BINANCE_API_KEY: 币安API密钥
# - BINANCE_SECRET_KEY: 币安API密钥
# - TELEGRAM_BOT_TOKEN: Telegram Bot Token
# - TELEGRAM_CHAT_ID: Telegram Chat ID
# - SYMBOLS: 要监控的交易对（逗号分隔，如：BTCUSDT,ETHUSDT）
```

### 3. 运行程序

```bash
# 方式一：使用启动脚本（推荐）
./run.sh

# 方式二：使用模块方式运行
python -m src.main

# 方式三：使用根目录入口脚本
python main.py

# 方式四：使用Docker
docker-compose up -d
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 必填 | 默认值 |
|--------|------|------|--------|
| BINANCE_API_KEY | 币安API密钥 | 是 | - |
| BINANCE_SECRET_KEY | 币安API密钥 | 是 | - |
| BINANCE_TESTNET | 是否使用测试网 | 否 | false |
| TELEGRAM_BOT_TOKEN | Telegram Bot Token | 是 | - |
| TELEGRAM_CHAT_ID | Telegram Chat ID | 是 | - |
| MONITOR_INTERVAL | 监控间隔（秒） | 否 | 60 |
| SYMBOLS | 监控的交易对 | 是 | - |
| OI_CHANGE_THRESHOLD | OI变化阈值（%） | 否 | 5.0 |
| PRICE_CHANGE_THRESHOLD | 价格变化阈值（%） | 否 | 3.0 |

## Docker部署

```bash
# 构建镜像
docker build -t binance-monitor .

# 运行容器
docker run -d \
  --name binance-monitor \
  --env-file .env \
  -v $(pwd)/logs:/app/logs \
  binance-monitor

# 或使用docker-compose
docker-compose up -d
```

## 开发

### 运行测试

```bash
pytest tests/
```

### 代码风格

```bash
# 格式化代码
black src/

# 检查代码风格
flake8 src/
```

## 许可证

MIT License

## 免责声明

本工具仅供学习交流使用，使用本工具进行交易造成的任何损失，开发者不承担责任。请谨慎使用，理性投资。

