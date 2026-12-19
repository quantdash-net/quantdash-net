"""Generate only the managed public project directory in the profile README."""

import summary as maintenance
import base64
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "quantdash-net"
START = "<!-- projects:start -->"
END = "<!-- projects:end -->"
GUIDE = {
    "quantdash": (
        "QuantDash",
        "用 Python 查询多市场行情快照和复权 K 线",
        "从单标的日线开始",
    ),
    "quantdash-akshare-adapter": (
        "适配器",
        "迁移 AKShare",
        "[在 Colab 试扫示例，无需 Key](https://colab.research.google.com/github/quantdash-net/quantdash-akshare-adapter/blob/main/examples/akshare-scan.ipynb)",
    ),
    "quantdash-datahub": (
        "DataHub",
        "下载本地数据",
        "用 `python hub.py --demo` 建立 SQLite",
    ),
    "quantdash-toolkit": (
        "Toolkit",
        "比较、筛选、研究",
        "用 `python toolkit.py report` 获取模拟报告",
    ),
    "quantdash-alerts": ("Alerts", "条件提醒", "在本地试运行到价提醒"),
    "quantdash-mcp": ("MCP", "在 AI 客户端调用行情", "[在 VS Code 中安装](https://github.com/quantdash-net/quantdash-mcp#在-vs-code-中安装)"),
    "quantdash-skills": ("Skills", "让 AI 按研究步骤工作", "[下载 12 个技能](https://github.com/quantdash-net/quantdash-skills/releases/latest) · [按需安装](https://github.com/quantdash-net/quantdash-skills#用-skills-cli-按需安装)"),
    "blog": (
        "Blog",
        "阅读行情接口选型、数据质量与回测案例",
        "浏览[研究博客](https://blog.quantdash.net/)",
    ),
}
TABLES = {
    "quantdash-mcp": ("试着问", "个工具"),
    "quantdash-toolkit": ("命令参数", "个工具"),
    "quantdash-skills": ("技能", "个技能"),
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def get(path, optional=False):
    request = urllib.request.Request(
        "https://api.github.com/" + path,
        headers={
            "User-Agent": "QuantDash-public-directory",
            "Cache-Control": "no-cache",
        },
    )
    token = os.getenv("PROFILE_ACTIONS_TOKEN")
    if token:
        request.add_unredirected_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.build_opener(NoRedirect).open(
            request, timeout=25
        ) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if optional and error.code in (404, 409):
            return None
        raise


def projects():
    found = {}
    page = 1
    while True:
        rows = get(
            f"users/{OWNER}/repos?type=owner&sort=full_name&per_page=100&page={page}"
        )
        if not isinstance(rows, list):
            raise ValueError("Invalid repository list")
        for repo in rows:
            if (
                repo["private"] is not False
                or repo["visibility"] != "public"
                or repo["owner"]["login"].lower() != OWNER
            ):
                continue
            name = repo["name"]
            if not re.fullmatch(r"[a-zA-Z0-9._-]+", name) or name in (".", ".."):
                raise ValueError("Invalid repository name")
            if name.lower() != OWNER:
                found[name.lower()] = repo
        if len(rows) < 100:
            return found
        page += 1


def plain(text, limit=42):
    text = re.sub(r"https?://\S+", "", text or "")
    text = re.sub(r"[^\w\u4e00-\u9fff ，、。！？：；（）+-]", " ", text)
    text = " ".join(text.split()).strip(" -")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def feature(key, readme, description):
    match = maintenance.MARK.search(readme)
    if match and plain(match[1]):
        return plain(match[1], 64)
    return "" if key in GUIDE else maintenance.intro(readme, description) or "了解项目"


def count_entries(key, readme):
    if key in TABLES:
        header, unit = TABLES[key]
        lines = readme.splitlines()
        for i, line in enumerate(lines):
            if line.startswith("| " + header + " |"):
                count = 0
                for row in lines[i + 2 :]:
                    if not row.startswith("|"):
                        break
                    count += 1
                if count:
                    return f"{count} {unit}"
    return ""


def row(key, repo):
    name = repo["name"]
    url = f"https://github.com/{OWNER}/{name}"
    path = f"repos/{OWNER}/{name}/"
    doc = get(path + "readme", True)
    readme = base64.b64decode(doc["content"]).decode("utf8", "replace") if doc else ""
    label, goal, first = GUIDE.get(
        key, (name, "了解项目", "查看 README" if doc else "查看仓库")
    )
    summary = feature(key, readme, repo.get("description"))
    goal = summary or goal
    if repo.get("fork"):
        label += " (Fork)"
    entry = f"[{label}]({url})"
    count = count_entries(key, readme)
    if count:
        entry += f"<br>{count}"
    if repo.get("archived"):
        goal = "已归档 · " + goal
    release = get(path + "releases/latest", True)
    recent = get(path + "commits?per_page=20", True) or []
    if (
        key not in GUIDE
        and maintenance.MARK.search(readme)
        and not repo.get("fork")
        and not repo.get("archived")
    ):

        def details(sha):
            if not re.fullmatch("[a-f0-9]{40}", sha):
                raise ValueError("Invalid revision")
            return get(path + "commits/" + sha)

        draft, status = maintenance.update(
            readme, repo.get("description"), recent, details
        )
        if status == "updated":
            goal = feature(key, draft, repo.get("description"))
    updates = []
    if release and not release["draft"] and not release["prerelease"]:
        version = re.sub(r"[^a-zA-Z0-9._+-]", "", release["tag_name"])[:24] or "正式版"
        if version:
            updates.append(f"[{version}]({url}/releases/latest)")
    for commit in recent:
        title = commit["commit"]["message"].split("\n")[0]
        change = re.match(
            r"^(?:feat(?:ure)?(?:\([^)]*\))?!?[:：]|新增|新功能[:：]|Add )\s*(.+)",
            title,
            re.I,
        )
        if change and plain(change[1]) and re.fullmatch("[a-f0-9]{40}", commit["sha"]):
            caption = plain(change[1])
            if not re.search("[一-龥]", caption):
                caption = "功能变更"
            updates.append(f"[{caption}]({url}/commit/{commit['sha']})")
            break
    if recent:
        date = recent[0]["commit"]["committer"]["date"][:10]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            updates.insert(0, f"[{date}]({url}/commits/)")
    return f"| {goal} | {entry} | {first} | {' · '.join(updates) or '—'} |"


def render(original):
    if (
        original.count(START) != 1
        or original.count(END) != 1
        or original.index(START) > original.index(END)
    ):
        raise ValueError("Check project markers")
    before = projects()
    lines = [
        "| 我要做什么 | 入口 | 第一步 | 最近提交与更新 |",
        "|---|---|---|---|",
    ]
    for key in dict.fromkeys([*GUIDE, *sorted(before)]):
        if key in before:
            lines.append(row(key, before[key]))
    after = projects()
    if {k: v["id"] for k, v in before.items()} != {
        k: v["id"] for k, v in after.items()
    }:
        raise ValueError("Public projects changed during sync. Retry.")
    return (
        original.split(START)[0]
        + START
        + "\n\n"
        + "\n".join(lines)
        + "\n\n"
        + END
        + original.split(END)[1]
    )


if __name__ == "__main__":
    path = Path(__file__).with_name("README.md")
    original = path.read_text()
    result = render(original)
    if result != original:
        path.write_text(result)
    print("Directory updated" if result != original else "No change")
