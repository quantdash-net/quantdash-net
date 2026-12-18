import unittest
from unittest.mock import patch
import sync_profile as p


def repo(name):
    return dict(
        name=name, id=name, private=False, visibility="public", owner={"login": p.OWNER}
    )


original = "保留\n" + p.START + "\n旧内容\n" + p.END + "\n末尾"


class Directory(unittest.TestCase):
    def test_visibility_and_removal(self):
        items = [
            repo(p.OWNER),
            repo("new-tool"),
            dict(repo("hidden"), private=True),
            dict(repo("internal"), visibility="internal"),
            dict(repo("other"), owner={"login": "elsewhere"}),
        ]

        def api(path, optional=False):
            if path.startswith("users/"):
                return items
            self.assertTrue(path.startswith("repos/quantdash-net/new-tool/"))

        with patch.object(p, "get", api):
            result = p.render(original)
            self.assertEqual(result.count("github.com/"), 1)
            self.assertIn("[new-tool]", result)
            self.assertEqual(p.render(result), result)
            items[1]["private"] = True
            updated = p.render(result)
            self.assertNotIn("new-tool", updated)
            self.assertTrue(updated.startswith("保留") and updated.endswith("末尾"))

    def test_pagination(self):
        with patch.object(
            p, "get", side_effect=[[repo(str(i)) for i in range(100)], [repo("last")]]
        ):
            self.assertEqual(len(p.projects()), 101)

    def test_interrupted_or_changed_list(self):
        for failure in [OSError(), []]:
            with patch.object(
                p, "get", side_effect=[[repo("one")], None, None, None, failure]
            ):
                with self.assertRaises((ValueError, OSError)):
                    p.render(original)
        with self.assertRaises(ValueError):
            p.render("无边界")

    def test_features(self):
        self.assertEqual(
            p.count_entries(
                "quantdash-mcp", "| 试着问 | 工具 |\n|---|---|\n|问|答|\n|问|答|"
            ),
            "2 个工具",
        )
        self.assertEqual(
            p.feature("tool", "<!-- profile-summary: 离线导出 -->", None), "离线导出"
        )
        self.assertNotIn("|", p.plain("hello | <img> [link](https://example.org)"))
        commit = dict(
            sha="a" * 40,
            commit=dict(
                message="feat(data): 增量下载", committer=dict(date="2026-12-18")
            ),
        )
        release = dict(draft=False, prerelease=False, tag_name="v1.2")
        with patch.object(p, "get", side_effect=[None, release, [commit]]):
            line = p.row("new", repo("new"))
            self.assertIn("v1.2", line)
            self.assertIn("增量下载", line)

    def test_summary_and_count_coexist(self):
        import base64

        doc = "<!-- profile-summary: 查询行情 -->\n| 技能 | 场景 |\n|---|---|\n|A|B|"
        payload = {"content": base64.b64encode(doc.encode()).decode()}
        with patch.object(p, "get", side_effect=[payload, None, []]):
            line = p.row("quantdash-skills", repo("quantdash-skills"))
        self.assertIn("查询行情", line)
        self.assertIn("1 个技能", line)
        self.assertNotIn("profile-summary", line)
