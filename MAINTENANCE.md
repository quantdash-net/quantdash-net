# 维护主页导航

北京时间每天 08:37 计划运行，GitHub 调度可能延迟。也可在 [Actions](https://github.com/quantdash-net/quantdash-net/actions/workflows/profile.yml) 手动运行。仅替换 README 中 projects:start 和 projects:end 之间的内容。修改固定文案时保留两行标记。无变化不提交。若连续 60 天无仓库活动，GitHub 可能停用公开仓库的定时任务，可在 Actions 重新启用。

脚本分页读取账号的公开仓库，排除主页自身。生成后复查公开列表。项目转私有、删除或转移后，下次成功同步移除该行，历史提交仍保留。归档项目会标注。请求失败或前后清单不一致时停止写入，检查日志后重试。工作流使用仅限主页仓库的 GitHub Actions 内置令牌读取公开 API 和提交导航，避免共享匿名请求额度不足。清单同时检查所有者、private 和 visibility，拒绝重定向。默认本地运行仍为匿名。无需个人 Token 或行情 Key。

新项目默认使用公开简介与仓库名。要让功能描述准确显示，可在该项目默认分支 README 独占一行写入以下标记，最多显示 42 个字符。请只写可公开的纯文本。

```markdown
<!-- profile-summary: 下载日线并增量写入 SQLite -->
```

每次调整公开功能、支持的市场或使用范围，都在同一提交中核对并更新 README 顶部的 profile-summary，保留一个标记。只写已实现的能力。标记优先于默认文字。MCP、Skills、Toolkit 在入口下独立显示 README 表格的条目数量，无需在标记中手写数量。其他已有项目沿用 sync_profile.py 的 GUIDE 入门指引。动态栏链接到最新提交记录、最新正式 Release 和最近 20 条默认分支提交中首条匹配 feat、feature、Add、新增或新功能的记录。日期为最近提交日期，功能链接可以指向更早的提交。没有明确标识的变化不自动推断含义。

本地运行 `python3 -B -m unittest` 和 `python3 -B sync_profile.py` 后查看 `git diff README.md`。
