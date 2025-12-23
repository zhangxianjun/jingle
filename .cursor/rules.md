# 项目开发规范

本文档定义了本项目的开发规范、代码风格和最佳实践，所有贡献者都应遵循这些规范。

## 目录

- [代码风格](#代码风格)
- [提交规范](#提交规范)
- [开发流程](#开发流程)
- [测试要求](#测试要求)
- [文档要求](#文档要求)
- [安全规范](#安全规范)
- [性能要求](#性能要求)

## 代码风格

### Python 代码规范

1. **遵循 PEP 8 规范**
   - 使用 4 个空格缩进，不使用 Tab
   - 行长度不超过 100 个字符
   - 使用有意义的变量和函数名

2. **类型提示**
   - 所有函数和类方法都应包含类型提示
   - 使用 `typing` 模块提供的类型注解
   ```python
   from typing import List, Dict, Optional
   
   def get_oi_data(symbol: str) -> Optional[Dict]:
       pass
   ```

3. **文档字符串**
   - 所有模块、类、函数都应包含文档字符串
   - 使用 Google 风格的文档字符串
   ```python
   def monitor_oi(symbols: List[str]) -> Dict[str, bool]:
       """
       监控指定交易对的持仓量变化
       
       Args:
           symbols: 要监控的交易对列表
           
       Returns:
           返回每个交易对的告警触发状态字典
       """
       pass
   ```

4. **导入顺序**
   - 标准库导入
   - 第三方库导入
   - 本地模块导入
   - 每组导入之间用空行分隔

5. **命名规范**
   - 类名：使用 `PascalCase`（如 `OIMonitor`）
   - 函数和变量名：使用 `snake_case`（如 `get_oi_data`）
   - 常量：使用 `UPPER_SNAKE_CASE`（如 `MAX_RETRY_COUNT`）
   - 私有方法/属性：使用单下划线前缀（如 `_internal_method`）

### 代码格式化工具

使用以下工具保持代码风格一致：

```bash
# 格式化代码
black src/ tests/

# 检查代码风格
flake8 src/ tests/

# 类型检查
mypy src/
```

## 提交规范

### Git 提交消息格式

使用约定式提交（Conventional Commits）格式：

```
<类型>(<范围>): <主题>

<正文>

<脚注>
```

**类型（Type）**：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码格式调整（不影响代码运行）
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建/工具链相关
- `perf`: 性能优化

**示例**：
```
feat(monitor): 添加资金费率监控功能

- 新增资金费率监控器
- 支持配置资金费率阈值
- 添加相关测试用例

Closes #123
```

### 分支管理

- `main`: 主分支，保持稳定可发布状态
- `develop`: 开发分支，用于集成新功能
- `feature/*`: 功能分支，从 `develop` 分支创建
- `fix/*`: 修复分支，从 `develop` 或 `main` 分支创建
- `hotfix/*`: 紧急修复分支，从 `main` 分支创建

### Pull Request 规范

1. **标题**：清晰描述 PR 的内容
2. **描述**：详细说明变更内容、原因和影响
3. **关联 Issue**：如果有关联的 Issue，请在描述中提及
4. **测试**：确保所有测试通过
5. **代码审查**：至少需要一名维护者审查通过

## 开发流程

### 1. 创建功能分支

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

### 2. 开发与测试

- 编写代码
- 编写/更新测试用例
- 运行测试确保通过
- 更新相关文档

### 3. 提交代码

```bash
git add .
git commit -m "feat(module): 描述你的更改"
```

### 4. 推送并创建 PR

```bash
git push origin feature/your-feature-name
```

在 GitHub/GitLab 上创建 Pull Request，目标分支为 `develop`。

## 测试要求

### 测试覆盖率

- 核心功能测试覆盖率应达到 **80%** 以上
- 关键业务逻辑测试覆盖率应达到 **100%**

### 测试文件组织

- 测试文件应放在 `tests/` 目录下
- 测试文件命名：`test_*.py`
- 测试类命名：`Test*`
- 测试方法命名：`test_*`

### 测试类型

1. **单元测试**：测试单个函数或方法
2. **集成测试**：测试模块间的交互
3. **端到端测试**：测试完整流程

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_binance_client.py

# 运行测试并生成覆盖率报告
pytest --cov=src --cov-report=html
```

### Mock 外部依赖

测试时应 Mock 外部 API 调用，避免实际调用：

```python
from unittest.mock import patch, AsyncMock

@patch('src.binance.client.BinanceClient.get_oi')
async def test_oi_monitor(mock_get_oi):
    mock_get_oi.return_value = {"openInterest": 1000}
    # 测试代码
```

## 文档要求

### 代码文档

- 所有公共 API 都应包含完整的文档字符串
- 复杂逻辑应添加注释说明
- 使用中文编写文档字符串和注释

### 项目文档

- `README.md`: 项目概述、快速开始指南
- `PROJECT_STRUCTURE.md`: 项目结构说明
- `QUICK_START.md`: 快速开始指南
- `rules.md`: 本文档，开发规范

### 更新文档

- 添加新功能时，更新相关文档
- 修改配置时，更新 `env.example` 和 `README.md`
- API 变更时，更新相关文档

## 安全规范

### API 密钥管理

- **禁止**在代码中硬编码 API 密钥
- **必须**使用环境变量或配置文件（不提交到 Git）
- `.env` 文件应添加到 `.gitignore`
- 使用 `env.example` 作为配置模板

### 敏感信息

- 不要在日志中输出敏感信息（API 密钥、Token 等）
- 不要在错误消息中暴露系统内部信息
- 提交代码前检查是否包含敏感信息

### 依赖安全

- 定期更新依赖包，修复安全漏洞
- 使用 `pip-audit` 检查依赖安全：
  ```bash
  pip install pip-audit
  pip-audit
  ```

## 性能要求

### 异步编程

- 所有 I/O 操作应使用异步方式（`async/await`）
- 避免阻塞事件循环的操作
- 使用 `asyncio.gather()` 并发执行多个异步任务

### 错误处理

- 使用 try-except 捕获异常
- 记录详细的错误日志
- 优雅处理 API 限流和网络错误
- 实现重试机制（带指数退避）

### 资源管理

- 及时关闭连接和释放资源
- 使用上下文管理器（`with` 语句）
- 避免内存泄漏

### 监控和日志

- 使用结构化日志（JSON 格式）
- 记录关键操作和错误
- 日志级别：DEBUG < INFO < WARNING < ERROR < CRITICAL
- 生产环境使用 INFO 级别，开发环境使用 DEBUG 级别

## 环境配置

### 开发环境

- Python 3.9+
- 使用虚拟环境（venv 或 conda）
- 安装开发依赖：`pip install -r requirements.txt`

### 代码质量工具

建议在提交前运行：

```bash
# 格式化
black src/ tests/

# 检查代码风格
flake8 src/ tests/

# 类型检查
mypy src/

# 运行测试
pytest

# 安全检查
pip-audit
```

## 异常处理规范

### 异常类型

- 使用具体的异常类型，避免使用裸露的 `except:`
- 自定义异常类应继承自合适的基类

```python
class BinanceAPIError(Exception):
    """币安 API 调用异常"""
    pass

class MonitorError(Exception):
    """监控器异常"""
    pass
```

### 错误日志

```python
try:
    result = await api_call()
except BinanceAPIError as e:
    logger.error(f"币安 API 调用失败: {e}", exc_info=True)
    raise
except Exception as e:
    logger.exception(f"未预期的错误: {e}")
    raise MonitorError(f"监控失败: {e}") from e
```

## 配置管理

### 环境变量

- 使用 `pydantic-settings` 管理配置
- 所有配置项都应有默认值或明确标记为必填
- 配置验证应在启动时进行

### 配置文件

- 不提交包含敏感信息的配置文件
- 使用 `.env.example` 作为模板
- 文档中说明所有配置项的含义和默认值

## 版本管理

### 版本号规范

遵循 [语义化版本](https://semver.org/lang/zh-CN/)：

- **主版本号**：不兼容的 API 修改
- **次版本号**：向下兼容的功能性新增
- **修订号**：向下兼容的问题修正

示例：`v1.2.3`

### 变更日志

- 在 `CHANGELOG.md` 中记录所有重要变更
- 按版本分组，标注变更类型（新增、修复、变更等）

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 遵循本文档的规范
4. 编写测试并确保通过
5. 提交 Pull Request
6. 等待代码审查

## 联系方式

如有疑问或建议，请通过以下方式联系：

- 提交 Issue
- 创建 Pull Request
- 联系项目维护者

---

**最后更新**: 2024年

**维护者**: 项目团队

