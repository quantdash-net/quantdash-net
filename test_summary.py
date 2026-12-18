import base64
import unittest
from unittest.mock import patch
import summary as s

OLD = "标题\n<!-- profile-summary: 行情下载 -->\n"
NAME = "quantdash-net/example"
REPO = dict(
    id=1,
    full_name=NAME,
    name="example",
    default_branch="main",
    private=False,
    visibility="public",
    archived=False,
    fork=False,
    description="多市场数据导出",
)
HEAD = {"commit": {"sha": "a" * 40}}


def change(message, files, text=OLD):
    return s.update(
        text,
        None,
        [dict(sha="abc", commit={"message": message})],
        lambda _: dict(files=files),
    )


class Summary(unittest.TestCase):
    def test_missing(self):
        text, status = s.update("# Demo\n\n批量查询日线。\n", None, [], None)
        self.assertEqual(status, "added")
        self.assertIn("profile-summary: 批量查询日线 -->", text)
        self.assertEqual(s.update(text, None, [], None)[0], text)
        self.assertEqual(s.update(OLD * 2, None, [], None)[0], OLD * 2)
        self.assertEqual(
            s.update("# demo", "https://example.org", [], None)[0], "# demo"
        )

    def test_feature(self):
        files = [dict(filename="hub.py", additions=2)]
        text, status = change("feat(hub): 支持增量同步", files)
        self.assertEqual(status, "updated")
        self.assertIn("行情下载；近期新增：增量同步", text)
        self.assertEqual(change(s.BOT, files, text)[0], text)
        self.assertEqual(change("fix: 处理异常", files)[0], OLD)
        self.assertEqual(change("feat: 计划支持新市场", files)[0], OLD)
        self.assertEqual(
            change(
                "feat: 添加新工具",
                files + [dict(filename="README.md", patch="+" + OLD.splitlines()[1])],
            )[0],
            OLD,
        )

    def test_readme_table(self):
        data = OLD + "| 技能 | 场景 |\n| [回撤分析](demo) | 验证 |"
        text, status = change(
            "docs: 新条目",
            [dict(filename="README.md", patch="+" + data.splitlines()[-1])],
            data,
        )
        self.assertIn("近期新增：回撤分析", text)

    def test_not_public(self):
        for delta in [
            dict(private=True),
            dict(visibility="internal"),
            dict(archived=True),
            dict(fork=True),
            dict(full_name="other/example"),
        ]:
            with patch.object(s, "request", return_value=dict(REPO, **delta)) as api:
                self.assertEqual(s.maintain(NAME), "excluded")
                self.assertEqual(api.call_count, 1)

    def test_write_and_races(self):
        doc = dict(
            path="README.md",
            type="file",
            content=base64.b64encode(b"# Demo"),
            encoding="base64",
            sha="original",
        )
        with patch.object(
            s, "request", side_effect=[REPO, HEAD, doc, REPO, HEAD, {}]
        ) as api:
            self.assertEqual(s.maintain(NAME), "added")
            path, body = api.call_args.args
            self.assertEqual(path, NAME + "/contents/README.md")
            self.assertEqual(body["sha"], "original")
            self.assertIn("多市场数据导出", base64.b64decode(body["content"]).decode())
        with patch.object(
            s, "request", side_effect=[REPO, HEAD, doc, dict(REPO, private=True)]
        ):
            self.assertEqual(s.maintain(NAME), "excluded")
        with patch.object(
            s,
            "request",
            side_effect=[REPO, HEAD, doc, REPO, {"commit": {"sha": "new"}}],
        ):
            with self.assertRaises(RuntimeError):
                s.maintain(NAME)


class Discovery(unittest.TestCase):
    def test_new_project_preview(self):
        import sync_profile

        doc = dict(content=base64.b64encode("# Demo\n\n分析股票成交量。".encode()))
        with patch.object(sync_profile, "get", side_effect=[doc, None, []]):
            self.assertIn(
                "分析股票成交量",
                sync_profile.row("example", dict(REPO, description=None)),
            )

    def test_unmanaged_only(self):
        import discover

        with (
            patch.object(
                discover.sync_profile, "projects", return_value={"example": REPO}
            ),
            patch.object(s, "request", side_effect=[{}, None, {"name": "summary.yml"}]),
            patch.object(s, "maintain", return_value="added") as run,
            patch("builtins.print"),
            patch.dict(discover.os.environ, {"SUMMARY_WRITE_TOKEN": ""}),
        ):
            discover.discover()
            run.assert_not_called()
            discover.os.environ["SUMMARY_WRITE_TOKEN"] = "test"
            discover.discover()
            discover.discover()
            run.assert_called_once_with(NAME)
