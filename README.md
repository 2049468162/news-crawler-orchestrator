# 多爬虫任务管理程序（上传版）

这是一个用于统一管理多个新闻平台爬虫任务的 Python 项目，支持图形界面（GUI）和命令行（CLI）两种运行方式。

项目目标是将多个独立爬虫整合到同一套调度框架中，实现：
- 统一启动与停止
- 统一任务勾选与运行间隔配置
- 统一日志管理
- 多任务并发执行

## 主要平台

当前集成的平台（11个）：
- 川观新闻
- 新华社新闻
- 财新新闻
- 上观新闻
- 时刻新闻
- 封面新闻
- 顶端新闻
- 海报新闻
- 湖北新闻
- 九派新闻
- 百度时评

## 项目结构（简要）

- `main.py`：项目主入口（默认启动 GUI）
- `core/`：核心调度与控制模块（配置、任务调度、执行器、日志等）
- `gui/`：PyQt5 图形界面
- `cli/`：命令行交互界面
- 各平台目录（如 `xinhuashe/`、`caixin/`、`shangguanxinwen/` 等）：对应站点爬虫实现
- `crawlers/`：统一框架读取的任务配置与数据目录
- `config/shared_config.json`：全局共享配置

## 运行环境

- Python 3.7+（建议 3.9+）
- Windows / Linux / macOS 均可运行（本项目主要在 Windows 场景下整理）

## 安装依赖

完整安装：

```bash
pip install -r requirements.txt
```

仅使用基础功能（常见场景）：

```bash
pip install requests PyQt5
```

使用国内镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 如何运行

默认启动 GUI：

```bash
python main.py
```

显式启动 GUI：

```bash
python main.py --gui
```

启动 CLI：

```bash
python main.py --cli
```

查看帮助：

```bash
python main.py --help
```

## 使用说明（简版）

1. 安装依赖
2. 启动 GUI 或 CLI
3. 在界面中选择需要运行的平台任务
4. 设置运行间隔后启动任务
5. 在日志区查看运行状态与异常信息


