"""
AI测试方向每日动态分析 - 自动化采集脚本

功能：
1. 从多个信息源抓取AI测试相关的最新动态
2. 使用关键词过滤相关内容
3. 生成结构化的Markdown每日报告

依赖安装：
    pip install requests feedparser beautifulsoup4 openai schedule

使用方式：
    python daily_report.py              # 立即生成一次报告
    python daily_report.py --schedule   # 每日定时自动生成
"""

import os
import json
import requests
import feedparser
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from pathlib import Path

# ============ 配置区 ============

KEYWORDS = [
    "AI testing", "LLM testing", "AI test automation",
    "model evaluation", "AI quality assurance",
    "prompt testing", "AI safety testing",
    "test generation AI", "machine learning testing",
    "AI测试", "大模型测试", "智能测试", "AI质量",
]

OUTPUT_DIR = Path("./reports")
REPORT_TEMPLATE = Path("./ai-testing-daily-report.md")

# 可选：配置OpenAI/Claude API用于生成摘要
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_BASE_URL = os.environ.get("AI_BASE_URL", "https://api.anthropic.com")

# ============ 数据源采集 ============


def fetch_arxiv(max_results=20):
    """从arXiv获取AI测试相关论文"""
    query = "cat:cs.SE+OR+cat:cs.AI+AND+(testing+OR+evaluation+OR+benchmark)"
    url = f"http://export.arxiv.org/api/query?search_query={query}&sortBy=submittedDate&sortOrder=descending&max_results={max_results}"

    try:
        feed = feedparser.parse(url)
        papers = []
        for entry in feed.entries:
            title = entry.title.replace("\n", " ")
            if any(kw.lower() in title.lower() or kw.lower() in entry.summary.lower() for kw in KEYWORDS):
                papers.append({
                    "title": title,
                    "url": entry.link,
                    "summary": entry.summary[:200],
                    "published": entry.published,
                    "source": "arXiv",
                })
        return papers
    except Exception as e:
        print(f"[arXiv] 采集失败: {e}")
        return []


def fetch_hackernews(max_items=30):
    """从Hacker News获取AI测试相关帖子"""
    url = "https://hacker-news.firebaseio.com/v0/topstories.json"

    try:
        resp = requests.get(url, timeout=10)
        story_ids = resp.json()[:max_items]
        items = []

        for sid in story_ids:
            story_url = f"https://hacker-news.firebaseio.com/v0/item/{sid}.json"
            story = requests.get(story_url, timeout=5).json()
            if story and "title" in story:
                title = story["title"]
                if any(kw.lower() in title.lower() for kw in KEYWORDS):
                    items.append({
                        "title": title,
                        "url": story.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                        "summary": "",
                        "published": datetime.fromtimestamp(story.get("time", 0)).isoformat(),
                        "source": "Hacker News",
                    })
        return items
    except Exception as e:
        print(f"[HN] 采集失败: {e}")
        return []


def fetch_github_trending():
    """从GitHub获取AI测试相关的trending仓库"""
    url = "https://github.com/trending?since=daily"

    try:
        resp = requests.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        repos = []

        for article in soup.select("article.Box-row"):
            name_el = article.select_one("h2 a")
            desc_el = article.select_one("p")
            if name_el:
                name = name_el.text.strip().replace("\n", "").replace(" ", "")
                desc = desc_el.text.strip() if desc_el else ""
                if any(kw.lower() in name.lower() or kw.lower() in desc.lower() for kw in KEYWORDS):
                    repos.append({
                        "title": name,
                        "url": f"https://github.com/{name}",
                        "summary": desc[:200],
                        "published": datetime.now().isoformat(),
                        "source": "GitHub Trending",
                    })
        return repos
    except Exception as e:
        print(f"[GitHub] 采集失败: {e}")
        return []


def fetch_rss_feeds():
    """从RSS源获取相关内容"""
    feeds = [
        "https://ai.googleblog.com/feeds/posts/default",
        "https://openai.com/blog/rss.xml",
    ]
    items = []

    for feed_url in feeds:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                summary = entry.get("summary", "")
                if any(kw.lower() in title.lower() or kw.lower() in summary.lower() for kw in KEYWORDS):
                    items.append({
                        "title": title,
                        "url": entry.get("link", ""),
                        "summary": summary[:200],
                        "published": entry.get("published", ""),
                        "source": feed_url.split("/")[2],
                    })
        except Exception as e:
            print(f"[RSS] {feed_url} 采集失败: {e}")

    return items


# ============ 报告生成 ============


def generate_report(all_items):
    """根据采集数据生成Markdown报告"""
    today = datetime.now().strftime("%Y-%m-%d")
    report_lines = [
        f"# AI测试方向每日动态分析报告",
        f"",
        f"> 自动生成日期：{today}",
        f"",
        f"---",
        f"",
    ]

    # 按来源分组
    by_source = {}
    for item in all_items:
        src = item["source"]
        by_source.setdefault(src, []).append(item)

    # 今日热点
    report_lines.append("## 一、今日热点\n")
    report_lines.append("| 序号 | 标题 | 来源 | 链接 |")
    report_lines.append("|------|------|------|------|")
    for i, item in enumerate(all_items[:10], 1):
        title = item["title"][:60]
        report_lines.append(f"| {i} | {title} | {item['source']} | [链接]({item['url']}) |")
    report_lines.append("")

    # 论文与研究
    if "arXiv" in by_source:
        report_lines.append("## 二、论文与研究\n")
        for paper in by_source["arXiv"][:5]:
            report_lines.append(f"### {paper['title']}")
            report_lines.append(f"- 链接：{paper['url']}")
            report_lines.append(f"- 摘要：{paper['summary']}...")
            report_lines.append("")

    # 开源项目
    if "GitHub Trending" in by_source:
        report_lines.append("## 三、开源项目动态\n")
        for repo in by_source["GitHub Trending"]:
            report_lines.append(f"- [{repo['title']}]({repo['url']}) — {repo['summary']}")
        report_lines.append("")

    # 行业资讯
    news_sources = [s for s in by_source if s not in ("arXiv", "GitHub Trending")]
    if news_sources:
        report_lines.append("## 四、行业资讯\n")
        for src in news_sources:
            for item in by_source[src][:3]:
                report_lines.append(f"- [{item['title']}]({item['url']}) — {item['source']}")
        report_lines.append("")

    # 关注方向
    report_lines.extend([
        "## 五、重点关注方向\n",
        "- AI测试工具与框架更新",
        "- 大模型评估基准（Benchmark）",
        "- 提示词工程测试策略",
        "- AI辅助自动化测试生成",
        "- 模型安全性与对抗测试",
        "- 数据质量与公平性检测",
        "",
        "---",
        f"*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
    ])

    return "\n".join(report_lines)


# ============ 主流程 ============


def run():
    """执行一次完整的采集和报告生成"""
    print(f"[{datetime.now()}] 开始采集AI测试动态...")

    all_items = []
    all_items.extend(fetch_arxiv())
    all_items.extend(fetch_hackernews())
    all_items.extend(fetch_github_trending())
    all_items.extend(fetch_rss_feeds())

    print(f"共采集到 {len(all_items)} 条相关信息")

    report = generate_report(all_items)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    output_file = OUTPUT_DIR / f"ai-testing-daily-{today}.md"
    output_file.write_text(report, encoding="utf-8")

    print(f"报告已生成：{output_file}")
    return output_file


if __name__ == "__main__":
    import sys

    if "--schedule" in sys.argv:
        import schedule
        import time

        schedule.every().day.at("09:00").do(run)
        print("定时任务已启动，每日09:00自动生成报告")
        print("按 Ctrl+C 停止")
        while True:
            schedule.run_pending()
            time.sleep(60)
    else:
        run()
