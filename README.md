# AI测试每日动态分析 - 使用说明

## 快速开始

### 1. 安装依赖

```bash
pip install requests feedparser beautifulsoup4 schedule
```

### 2. 运行方式

```bash
# 立即生成一次报告
python daily_report.py

# 每日定时自动生成（09:00）
python daily_report.py --schedule
```

### 3. 输出位置

报告自动保存在 `./reports/` 目录下，文件名格式：`ai-testing-daily-YYYY-MM-DD.md`

## 信息源

| 来源 | 内容 | 更新频率 |
|------|------|----------|
| arXiv | AI测试相关论文 | 每日 |
| Hacker News | 技术社区热点 | 实时 |
| GitHub Trending | 开源项目动态 | 每日 |
| Google AI Blog | 谷歌AI研究 | 不定期 |
| OpenAI Blog | OpenAI动态 | 不定期 |

## 自定义配置

### 修改关键词

编辑 `daily_report.py` 中的 `KEYWORDS` 列表，添加你关注的关键词：

```python
KEYWORDS = [
    "AI testing", "LLM testing", "AI test automation",
    # 添加自定义关键词
    "your keyword here",
]
```

### 添加RSS源

在 `fetch_rss_feeds()` 函数中添加新的RSS地址：

```python
feeds = [
    "https://ai.googleblog.com/feeds/posts/default",
    "https://your-new-source.com/rss",
]
```

### 配置AI摘要（可选）

设置环境变量启用AI自动生成摘要：

```bash
export AI_API_KEY="your-api-key"
export AI_BASE_URL="https://api.anthropic.com"
```

## 文件结构

```
.
├── README.md                    # 本文件
├── ai-testing-daily-report.md   # 报告模板
├── daily_report.py              # 自动化采集脚本
└── reports/                     # 生成的报告目录
    ├── ai-testing-daily-2026-05-10.md
    └── ...
```

## 扩展建议

- **Windows定时任务**：使用任务计划程序设置每日自动运行
- **Linux/Mac Cron**：`0 9 * * * cd /path/to/project && python daily_report.py`
- **CI/CD集成**：配合GitHub Actions每日自动生成并推送报告
