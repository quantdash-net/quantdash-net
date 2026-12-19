# QuantDash · 金融数据与量化研究工具

<!-- profile-summary: 自动汇总公开量化项目、入门指引和功能更新 -->
<!-- 项目功能变更时，同步核对并更新上方的主页简介。 -->

通过 Python SDK、REST API 和本地 AI 工具访问 A 股、ETF、港股、美股行情，先用模拟输入验证流程。真实查询需要个人凭据和对应市场权限。

[网站](https://quantdash.net/) · [接口文档](https://docs.quantdash.net/) · [研究博客](https://blog.quantdash.net/) · [量研台](https://quantdash-marketlab.pages.dev/) · [套餐权限](https://quantdash.net/pricing/)

<!-- projects:start -->

| 我要做什么 | 入口 | 第一步 | 最近提交与更新 |
|---|---|---|---|
| 用 Python 查询多市场行情快照和复权 K 线 | [QuantDash](https://github.com/quantdash-net/QuantDash) | 从单标的日线开始 | [2026-12-18](https://github.com/quantdash-net/QuantDash/commits/) · [功能变更](https://github.com/quantdash-net/QuantDash/commit/d2c8e6b8a344c4a89a4d9dcb17734f21cc6c0c44) |
| 扫描 AKShare 调用、迁移多市场行情并对照前复权价格与成交量 | [适配器](https://github.com/quantdash-net/quantdash-akshare-adapter) | [在 Colab 试扫示例，无需 Key](https://colab.research.google.com/github/quantdash-net/quantdash-akshare-adapter/blob/main/examples/akshare-scan.ipynb) | [2026-12-19](https://github.com/quantdash-net/quantdash-akshare-adapter/commits/) · [功能变更](https://github.com/quantdash-net/quantdash-akshare-adapter/commit/dd5950ccf2e1b39b4ea79936e6f9b47a2b97ba27) |
| 批量下载行情到 SQLite，导出 CSV 或 Parquet | [DataHub](https://github.com/quantdash-net/quantdash-datahub) | 用 `python hub.py --demo` 建立 SQLite | [2026-12-18](https://github.com/quantdash-net/quantdash-datahub/commits/) |
| 支持 DataHub 日线报告、盘前筛选、热力图和均线回测 | [Toolkit](https://github.com/quantdash-net/quantdash-toolkit)<br>10 个工具 | 用 `python toolkit.py report` 获取模拟报告 | [2026-12-18](https://github.com/quantdash-net/quantdash-toolkit/commits/) |
| 监控涨跌、放量和到价，通过微信或飞书等渠道提醒 | [Alerts](https://github.com/quantdash-net/quantdash-alerts) | 在本地试运行到价提醒 | [2026-12-18](https://github.com/quantdash-net/quantdash-alerts/commits/) · [功能变更](https://github.com/quantdash-net/quantdash-alerts/commit/820675c0a9bce8d8e44a49fa5f955ced381b19bb) |
| 从 PyPI 安装 8 个只读行情工具，在 AI 客户端查行情、看五档和对比股票 | [MCP](https://github.com/quantdash-net/quantdash-mcp)<br>8 个工具 | [在 VS Code 中安装](https://github.com/quantdash-net/quantdash-mcp#在-vs-code-中安装) | [2026-12-19](https://github.com/quantdash-net/quantdash-mcp/commits/) · [功能变更](https://github.com/quantdash-net/quantdash-mcp/commit/cfcc7fca89b73a184905af542c05508977b513b4) |
| 通过 Skills CLI 或 Claude Code 安装 12 个研究技能，支持 AKShare 迁移；近期新增：盘前候选池 | [Skills](https://github.com/quantdash-net/quantdash-skills)<br>12 个技能 | [下载 12 个技能](https://github.com/quantdash-net/quantdash-skills/releases/latest) · [按需安装](https://github.com/quantdash-net/quantdash-skills#用-skills-cli-按需安装) | [2026-12-19](https://github.com/quantdash-net/quantdash-skills/commits/) · [v0.1.1](https://github.com/quantdash-net/quantdash-skills/releases/latest) |
| 阅读行情接口选型、数据质量与回测案例 | [Blog](https://github.com/quantdash-net/blog) | 浏览[研究博客](https://blog.quantdash.net/) | [2026-12-18](https://github.com/quantdash-net/blog/commits/) |
| A collection of MCP servers | [awesome-mcp-servers (Fork)](https://github.com/quantdash-net/awesome-mcp-servers) | 查看 README | [2026-12-16](https://github.com/quantdash-net/awesome-mcp-servers/commits/) · [功能变更](https://github.com/quantdash-net/awesome-mcp-servers/commit/0cee1749240054db21cc5034d5e4e50dcb0ca251) |

<!-- projects:end -->

不在仓库、Issue、聊天或截图中分享密钥。开源示例不授予行情转售、公开分发或其他商业许可。研究工具不自动下单。
