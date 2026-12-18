"""Inspect public projects without a per-repository summary workflow."""

import os
import urllib.error
import summary
import sync_profile


def discover():
    for repo in sync_profile.projects().values():
        name = summary.OWNER + "/" + repo["name"]
        if not summary.allowed(repo, name):
            continue
        installed = summary.request(
            name + "/contents/.github/workflows/summary.yml", optional=True
        )
        if installed:
            continue
        if not os.getenv("SUMMARY_WRITE_TOKEN"):
            print(
                f"::warning::{name} needs summary.yml or a scoped writer to update its README"
            )
            continue
        try:
            print(name, summary.maintain(name))
        except urllib.error.HTTPError as error:
            print(f"::warning::{name} write skipped (HTTP {error.code})")


if __name__ == "__main__":
    discover()
