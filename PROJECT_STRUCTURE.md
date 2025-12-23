# 项目结构说明

## 目录结构

```
jingle/
├── src/                          # 源代码目录
│   ├── __init__.py
│   ├── main.py                   # 主程序入口
│   ├── binance/                  # 币安API模块
│   │   ├── __init__.py
│   │   ├── client.py            # 币安API客户端封装
│   │   └── models.py            # 数据模型（OI、价格等）
│   ├── monitor/                  # 监控模块
│   │   ├── __init__.py
│   │   ├── base.py              # 监控基类
│   │   ├── oi_monitor.py        # OI（持仓量）监控
│   │   └── price_monitor.py     # 价格监控
│   ├── telegram/                 # Telegram告警模块
│   │   ├── __init__.py
│   │   └── bot.py               # Telegram Bot客户端
│   └── utils/                    # 工具模块
│       ├── __init__.py
│       ├── config.py            # 配置管理
│       └── logger.py            # 日志配置
├── config/                       # 配置文件目录
├── logs/                         # 日志文件目录
├── tests/                        # 测试文件
│   ├── __init__.py
│   └── test_binance_client.py   # 币安客户端测试
├── .env.example                  # 环境变量示例文件
├── .gitignore                    # Git忽略文件
├── requirements.txt              # Python依赖
├── Dockerfile                    # Docker镜像构建文件
├── docker-compose.yml            # Docker Compose配置
├── setup.py                      # 安装脚本
├── run.sh                        # 启动脚本
├── README.md                     # 项目文档
└── PROJECT_STRUCTURE.md          # 项目结构说明（本文件）
```

## 模块说明

### 1. binance 模块
- **client.py**: 封装币安API调用，提供获取OI和价格的方法
- **models.py**: 定义数据结构（OpenInterest、PriceData等）

### 2. monitor 模块
- **base.py**: 监控基类，提供通用功能（冷却时间管理、历史数据存储等）
- **oi_monitor.py**: OI监控器，监控持仓量变化并触发告警
- **price_monitor.py**: 价格监控器，监控价格变化并触发告警

### 3. telegram 模块
- **bot.py**: Telegram Bot封装，提供发送告警消息的功能

### 4. utils 模块
- **config.py**: 配置管理，使用pydantic-settings管理环境变量
- **logger.py**: 日志配置，使用loguru进行日志管理

### 5. main.py
- 主程序入口，启动监控服务，使用APScheduler进行定时调度

## 核心功能流程

1. **初始化阶段**
   - 加载配置（环境变量）
   - 初始化币安客户端
   - 初始化Telegram Bot
   - 初始化监控器（OI和价格）

2. **监控循环**
   - 按配置的间隔时间执行监控
   - 获取OI和价格数据
   - 与历史数据对比，计算变化百分比
   - 如果超过阈值，检查冷却时间后发送告警

3. **告警机制**
   - 通过Telegram Bot发送格式化消息
   - 包含交易对、变化方向、变化幅度等信息
   - 支持冷却时间，避免频繁告警

## 扩展建议

1. **数据持久化**: 可以添加数据库存储历史数据
2. **更多监控指标**: 可以扩展监控资金费率、成交量等
3. **告警渠道**: 可以添加邮件、钉钉等告警渠道
4. **Web界面**: 可以添加Web界面查看监控状态和历史数据
5. **策略支持**: 可以添加自定义策略和规则配置

