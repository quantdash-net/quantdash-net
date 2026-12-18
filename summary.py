"""Public README maintenance. No checkout or execution of project code."""

import base64
import json
import os
import re
import urllib.error
import urllib.request
from urllib.parse import quote

OWNER = "quantdash-net"
MARK = re.compile(r"^<!-- profile-summary: ([^\r\n]*?) -->\r?$", re.M)
FEATURE = re.compile(
    r"^(?:feat(?:ure)?(?:\([^)]*\))?!?[:：]|新增|新功能[:：]|add(?:s)? |support )\s*(.+)",
    re.I,
)
BOT = "docs: sync public profile summary"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path, body=None, optional=False):
    key = "SUMMARY_WRITE_TOKEN" if body is not None else "PROFILE_ACTIONS_TOKEN"
    headers = {
        "User-Agent": "QuantDash-profile-summary",
        "Cache-Control": "no-cache",
        "Content-Type": "application/json",
    }
    if os.getenv(key):
        headers["Authorization"] = "Bearer " + os.environ[key]
    elif body is not None:
        raise RuntimeError("Missing write token")
    req = urllib.request.Request(
        "https://api.github.com/repos/" + path,
        headers=headers,
        method="PUT" if body is not None else "GET",
        data=json.dumps(body).encode() if body is not None else None,
    )
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if optional and exc.code == 404:
            return None
        raise


def clean(text):
    text = (text or "").strip()
    if re.search(
        r"https?://|@|<!--|-->|[A-Za-z0-9_]{32,}|(?:token|password|secret|api[_ -]?key)\s*[:=]|计划|暂不|尚未|不支持|待实现|TODO|roadmap|planned|deprecated|revert|draft|wip\b",
        text,
        re.I,
    ):
        return ""
    text = re.sub(r"[^\w\u4e00-\u9fff ，、。？！：；（）+-]", " ", text)
    return " ".join(text.split()).strip(" -。")


def intro(readme, description):
    candidates = [description]
    for line in readme.splitlines():
        if line.startswith(("```", "~~~", "## ")):
            break
        if re.match(r"^[\w\u4e00-\u9fff]", line):
            candidates.append(line)
    for source in candidates:
        text = clean(re.split(r"[。！\n]|\s+\|\s+", source or "")[0])
        if 4 <= len(text) <= 42 and "--" not in text:
            return text
    return ""


def from_patch(patch, readme):
    for line in patch.splitlines():
        if not line.startswith("+") or line[1:] not in readme.splitlines():
            continue
        added = line[1:].strip()
        match = re.match(
            r"^(?:[-*] |#{2,4} )?(?:新增|新功能[:：]|现已支持|支持)\s*(.+)", added
        )
        if match:
            yield match[1]
        if added.startswith("|"):
            cells = [x.strip(" `") for x in added.strip("|").split("|")]
            for header, index in [
                ("| 技能 |", 0),
                ("| 命令参数 |", 1),
                ("| 试着问 |", 1),
            ]:
                if (
                    header in readme
                    and len(cells) > index
                    and not added.startswith(header)
                ):
                    yield re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", cells[index])


def update(readme, description, commits, details):
    if "<!-- profile-summary:off -->" in readme:
        return readme, "excluded"
    marks = list(MARK.finditer(readme))
    if len(marks) > 1 or len(marks) != readme.count("<!-- profile-summary:"):
        return readme, "review ambiguous marker"
    old = marks[0][1] if marks else ""
    if not old:
        value = intro(readme, description)
        if not value:
            return readme, "review missing project description"
    else:
        value = old
        for commit in commits:
            title = commit["commit"]["message"].split("\n")[0]
            if title == BOT:
                break
            detail = details(commit["sha"])
            files = detail["files"]
            docs = [f for f in files if f["filename"].lower() == "readme.md"]
            if any(
                "patch" not in f
                or re.search(r"^[+-]<!-- profile-summary:", f["patch"], re.M)
                for f in docs
            ):
                break
            if len(commit.get("parents", [])) > 1:
                continue
            candidates = [item for f in docs for item in from_patch(f["patch"], readme)]
            match = FEATURE.match(title)
            if match and any(
                f["filename"]
                .lower()
                .endswith(
                    (".py", ".ts", ".js", ".rs", ".go", ".tsx", ".java", "skill.md")
                )
                and f.get("additions", 0) > 0
                and not re.search(r"(^|/)(tests?|test_)", f["filename"])
                for f in files
            ):
                candidates.append(match[1])
            for raw in candidates:
                item = clean(
                    re.sub(r"^(?:新增|支持|add |support )", "", raw, flags=re.I)
                )
                if not item or item in old:
                    continue
                base = old.split("；近期新增：")[0]
                proposed = base + "；近期新增：" + item
                if len(item) >= 2 and len(proposed) <= 64 and "--" not in proposed:
                    value = proposed
                    break
            if value != old:
                break
            if match or candidates:
                return readme, "review feature wording"
        if value == old:
            return readme, "unchanged"
    marker = f"<!-- profile-summary: {value} -->"
    if marks:
        return readme[: marks[0].start(1)] + value + readme[
            marks[0].end(1) :
        ], "updated"
    nl = "\r\n" if "\r\n" in readme else "\n"
    return readme.rstrip("\r\n") + nl + nl + marker + nl, "added"


def allowed(repo, name):
    return (
        repo["private"] is False
        and repo["visibility"] == "public"
        and repo["full_name"].lower() == name.lower()
        and not repo["archived"]
        and not repo.get("disabled")
        and not repo["fork"]
    )


def maintain(name):
    if not re.fullmatch(r"quantdash-net/[A-Za-z0-9_.-]+", name) or name.split("/")[
        1
    ] in (".", ".."):
        raise ValueError("Invalid project")
    repo = request(name)
    if not allowed(repo, name):
        return "excluded"
    branch = repo["default_branch"]
    head = request(name + "/branches/" + quote(branch, safe=""), optional=True)
    if not head:
        return "review empty repository"
    sha = head["commit"]["sha"]
    doc = request(name + "/readme?ref=" + sha, optional=True)
    path = doc["path"] if doc else "README.md"
    if doc and (
        path.lower() != "readme.md"
        or doc["type"] != "file"
        or doc["encoding"] != "base64"
    ):
        return "review nonstandard README"
    text = (
        base64.b64decode(doc["content"]).decode() if doc else "# " + repo["name"] + "\n"
    )
    recent = (
        request(name + "/commits?per_page=20&sha=" + sha) if MARK.search(text) else []
    )
    result, status = update(
        text,
        repo.get("description"),
        recent,
        lambda ref: request(name + "/commits/" + ref),
    )
    if result == text:
        return status
    current = request(name)
    if (
        not allowed(current, name)
        or current["id"] != repo["id"]
        or current["default_branch"] != branch
    ):
        return "excluded"
    if request(name + "/branches/" + quote(branch, safe=""))["commit"]["sha"] != sha:
        raise RuntimeError("Branch changed, retry")
    body = {
        "branch": branch,
        "message": BOT,
        "content": base64.b64encode(result.encode()).decode(),
    }
    if doc:
        body["sha"] = doc["sha"]
    request(name + "/contents/" + path, body)
    return status


if __name__ == "__main__":
    status = maintain(os.environ["GITHUB_REPOSITORY"])
    print(("::warning::" if status.startswith("review") else "") + status)
