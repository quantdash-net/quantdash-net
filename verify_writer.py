"""Read-only checks for the optional cross-project README writer."""

import json
import os
import urllib.request

import summary
import sync_profile


def read(path):
    req = urllib.request.Request(
        "https://api.github.com/" + path,
        headers={"User-Agent": "QuantDash-summary-check", "Cache-Control": "no-cache"},
    )
    req.add_unredirected_header(
        "Authorization", "Bearer " + os.environ["SUMMARY_WRITE_TOKEN"]
    )
    with urllib.request.build_opener(summary.NoRedirect).open(
        req, timeout=20
    ) as response:
        scopes = {
            s.strip()
            for s in response.headers.get("X-OAuth-Scopes", "").split(",")
            if s.strip()
        }
        return json.load(response), scopes


def verify():
    if not os.getenv("SUMMARY_WRITE_TOKEN"):
        raise SystemExit("PROFILE_SUMMARY_WRITER is missing")
    user, scopes = read("user")
    owner = user["login"].lower() == summary.OWNER
    print("Writer authentication successful. Account owner match:", owner, flush=True)
    print(
        "public_repo present:",
        "public_repo" in scopes,
        "full repo scope present:",
        "repo" in scopes,
        flush=True,
    )
    if "repo" in scopes:
        raise SystemExit("Writer has unnecessary private repository scope")
    if scopes and "public_repo" not in scopes:
        raise SystemExit("Missing public_repo scope")
    if not scopes or not owner:
        print(
            "::warning::Automatic write coverage for future public projects cannot be confirmed"
        )
    checked = 0
    for repo in sync_profile.projects().values():
        name = summary.OWNER + "/" + repo["name"]
        if not summary.allowed(repo, name):
            continue
        live, _ = read("repos/" + name)
        if not summary.allowed(live, name) or live["id"] != repo["id"]:
            raise SystemExit("Public inventory changed")
        if not live.get("permissions", {}).get("push"):
            raise SystemExit("Push permission not confirmed for " + name)
        checked += 1
    print("Public project push permissions confirmed:", checked)
    if not checked:
        raise SystemExit("No eligible project to verify")


if __name__ == "__main__":
    verify()
