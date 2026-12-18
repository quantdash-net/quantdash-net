# 维护主页导航

北京时间每天 08:37 计划运行，GitHub 调度可能延迟。也可在 [Actions](https://github.com/quantdash-net/quantdash-net/actions/workflows/profile.yml) 手动运行。仅替换 README 中 projects:start 和 projects:end 之间的内容。修改固定文案时保留两行标记。无变化不提交。若连续 60 天无仓库活动，GitHub 可能停用公开仓库的定时任务，可在 Actions 重新启用。

脚本分页读取账号的公开仓库，排除主页自身。生成后复查公开列表。项目转私有、删除或转移后，下次成功同步移除该行，历史提交仍保留。归档项目会标注。请求失败或前后清单不一致时停止写入，检查日志后重试。工作流使用仅限主页仓库的 GitHub Actions 内置令牌读取公开 API 和提交导航，避免共享匿名请求额度不足。清单同时检查所有者、private 和 visibility，拒绝重定向。默认本地运行仍为匿名。无需个人 Token 或行情 Key。

新项目默认使用公开简介与仓库名。要让功能描述准确显示，可在该项目默认分支 README 独占一行写入以下标记，建议核心简介不超过 42 个字符，含自动补充内容最多显示 64 个字符。请只写可公开的纯文本。

```markdown
<!-- profile-summary: 下载日线并增量写入 SQLite -->
```

每次调整公开功能、支持的市场或使用范围，都在同一提交中核对并更新 README 顶部的 profile-summary，保留一个标记。只写已实现的能力。标记优先于默认文字。MCP、Skills、Toolkit 在入口下独立显示 README 表格的条目数量，无需在标记中手写数量。其他已有项目沿用 sync_profile.py 的 GUIDE 入门指引。动态栏链接到最新提交记录、最新正式 Release 和最近 20 条默认分支提交中首条匹配 feat、feature、Add、新增或新功能的记录。日期为最近提交日期，功能链接可以指向更早的提交。没有明确标识的变化不自动推断含义。

本地运行 `python3 -B -m unittest` 和 `python3 -B sync_profile.py` 后查看 `git diff README.md`。

## 项目 README 自动维护

已接入项目在 main 推送后、每天北京时间 07:13 和手动触发时检查。首页 08:37 独立汇总，延迟的项目会在下一轮显示。每个项目使用自己的内置令牌，仅请求 GitHub API，不执行项目代码。脚本固定到审核过的提交。升级时更新 [工作流模板](summary-workflow.yml) 的 ref 和各项目副本。只写公开、未归档、非 fork 的本账号仓库，回写前再次检查可见性、默认分支、HEAD 和原文件版本。

- 缺少标记时，先读公开 About 简介，再找 README 开头的简短说明。无 README 但有默认分支和明确简介时可新建 README.md。空仓库、非标准 README、标记重复或信息不足时查看 Actions 警告。
- 已有标记时，检查默认分支最近 20 条提交，遇到上一次标记修改或自动提交即停止。提取 README 新增的「支持」「新增」等说明、约定工具表格新增行，或含源码新增行的 feat、Add 等提交标题。保留原始核心简介并替换「；近期新增：」之后的内容。工具总数自动统计。
- 比如提交 `feat: 支持增量同步` 且实际修改了 Python 实现，简介可从「行情下载」变成「行情下载；近期新增：增量同步」。规则不理解任意源码语义。删除功能、范围变化、未标明用途的修改和误判需手工核对。可在 README 单独加入 `<!-- profile-summary:off -->` 暂停自动改写。

## 新公开仓库

主页始终自动发现新仓库。未配置回写权限时仍可展示公开简介，并在任务日志中提示。为新项目复制本仓库 summary-workflow.yml 到 .github/workflows/summary.yml 即可独立维护，非 main 分支请调整 push 过滤条件。新项目也可以从包含该文件的模板创建。

可选方案是在主页仓库 Actions Secrets 配置 PROFILE_SUMMARY_WRITER，仅授权目标公开项目的 Contents 读写。discover.py 只对未接入本地工作流的合格仓库调用该凭据，读取仍用主页令牌。新增目标仓库必须在授权范围内。无需授予私有仓库权限。受保护分支仍遵循仓库规则。
