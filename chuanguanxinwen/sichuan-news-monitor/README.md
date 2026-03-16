# 川观新闻监控系统

实时监控川观新闻"热评"频道，自动去重并保存文章信息。

## 功能特性

- ✅ 实时监控川观新闻API
- ✅ 自动去重（SHA256哈希）
- ✅ 数据持久化（JSON格式）
- ✅ 原子写入（防止数据损坏）
- ✅ 优雅关闭（Ctrl+C）
- ✅ 错误恢复机制

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行演示

使用模拟数据测试系统：

```bash
python demo.py
```

### 3. 启动监控

```bash
python main.py
```

或使用快捷脚本：
- Windows: 双击 `run.bat`
- Linux/Mac: `bash run.sh`

### 4. 停止监控

按 `Ctrl+C` 优雅停止

## 输出格式

文章保存在 `articles.json` 文件中：

```json
[
  {
    "title": "文章标题",
    "time": "2026-01-27 18:35:03",
    "timestamp": 1769510103000,
    "comment_count": 13,
    "like_count": 48,
    "hash": "a2c887ce..."
  }
]
```

字段说明：
- `title`: 文章标题
- `time`: 发布时间（可读格式）
- `timestamp`: 发布时间戳（毫秒）
- `comment_count`: 评论数量
- `like_count`: 点赞数量
- `hash`: 文章唯一标识（用于去重）

## 配置说明

编辑 `config.json` 调整参数：

```json
{
  "polling_interval": 0.5,
  "output_file": "articles.json",
  "log_level": "INFO"
}
```

- `polling_interval`: 轮询间隔（秒）
- `output_file`: 输出文件路径
- `log_level`: 日志级别（DEBUG, INFO, WARNING, ERROR）

## 项目结构

```
sichuan-news-monitor/
├── src/                    # 源代码
│   ├── api_client.py      # API客户端
│   ├── config_manager.py  # 配置管理
│   ├── hash_manager.py    # 哈希管理
│   ├── storage_manager.py # 存储管理
│   ├── monitor.py         # 监控器
│   └── logger.py          # 日志模块
├── main.py                 # 主程序
├── demo.py                 # 演示程序
├── config.json             # 配置文件
├── requirements.txt        # 依赖列表
└── README.md               # 本文件
```

## 网络连接问题

如果遇到网络连接超时错误，请查看 `网络连接问题解决方案.md`。

主要原因：
- Token/Sign可能已过期
- 服务器检测到非移动设备请求

解决方法：
1. 使用手机抓包工具（HttpCanary等）
2. 打开川观新闻APP，刷新"热评"频道
3. 抓取 `/getList` 接口的请求
4. 更新 `src/api_client.py` 中的认证参数

详细步骤请查看 `网络连接问题解决方案.md`

## 日志示例

```
[2026-01-27 22:04:56] INFO - 监控器启动，轮询间隔: 0.5秒
[2026-01-27 22:04:56] INFO - 加载了 0 个现有哈希值
[2026-01-27 22:04:56] INFO - 存储新文章: 省委常委会召开会议... (点赞: 48, 评论: 13)
[2026-01-27 22:04:57] DEBUG - 检测到重复文章: 某标题 (哈希: a2c887ce...)
```

## 常见问题

**Q: 为什么没有获取到文章？**  
A: 检查网络连接和API配置，查看日志了解详情。可能需要更新Token。

**Q: 如何修改轮询间隔？**  
A: 编辑 `config.json` 中的 `polling_interval` 参数。

**Q: 数据存储在哪里？**  
A: 默认存储在 `articles.json`，可在配置中修改。

**Q: 如何查看详细日志？**  
A: 将 `log_level` 改为 `DEBUG`。

## 技术栈

- Python 3.8+
- requests - HTTP请求
- hashlib - SHA256哈希
- json - 数据序列化

## 许可证

MIT License

## 更新日志

### v1.0.0 (2026-01-27)
- 初始版本发布
- 实现基本监控功能
- 支持自动去重
- 简化数据格式
