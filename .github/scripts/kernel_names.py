#!/usr/bin/env python3
"""Kernel file names: the root manager's name in them and the build stamp.

    6.1.157-android14-2025-12-SukiSU-Nova-Ace5-20270102-0354-KRILIKD-AnyKernel3
    kernel version and patch level | root | phone | build date and time, Moscow

The stamp tells several saved versions of one kernel apart. It is the start of the run, so every
file of a run has the same one; the kernels of one group build share the start of that group build.
Builds before 02.01.2027 have no stamp and say SukiSU-Ultra: plain() reads both forms.

`kernel_names.py stamp` prints the stamp of the current run (GITHUB_REPOSITORY, GITHUB_RUN_ID).
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

MOSCOW = timezone(timedelta(hours=3))
STAMP = re.compile(r"-20\d{6}-\d{4}(?=$|-KRILIKD-AnyKernel3(?:\.zip)?$|-BuildInfo$|-Pins$)")
GROUP_RUN = re.compile(r"ASB-group-(\d+)-(\d+)-")


def root_name(text: str) -> str:
    """SukiSU-Nova in file names, pins and saved builds made while it was called SukiSU-Ultra here.
    The upstream repository is still SukiSU-Ultra/SukiSU-Ultra: never pass its URL through this."""
    return text.replace("SukiSU-Ultra", "SukiSU-Nova")


def plain(name: str) -> str:
    """The name without the build stamp and with the current root name: what two builds of the
    same kernel have in common."""
    return root_name(STAMP.sub("", name))


def _api(path: str) -> dict:
    return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)


def stamp(repo: str, run_id: str, api=_api, now=None) -> str:
    """created_at does not move when failed jobs of a run are run again, so a second attempt
    replaces its file instead of leaving two. Without the API the current time is used."""
    started = None
    try:
        run = api(f"repos/{repo}/actions/runs/{run_id}")
        started = run["created_at"]
        group = GROUP_RUN.match(str(run.get("display_title") or ""))
        if group:
            started = api(f"repos/{repo}/actions/runs/{group[1]}/attempts/{group[2]}")["run_started_at"]
    except (subprocess.CalledProcessError, OSError, ValueError, KeyError, TypeError) as error:
        print(f"::warning::build stamp: GitHub API failed ({type(error).__name__}), "
              f"using {started or 'the current time'}", file=sys.stderr)
    moment = (datetime.fromisoformat(started.replace("Z", "+00:00")) if started
              else now or datetime.now(timezone.utc))
    return moment.astimezone(MOSCOW).strftime("%Y%m%d-%H%M")


if __name__ == "__main__":
    if sys.argv[1:] != ["stamp"]:
        sys.exit("usage: kernel_names.py stamp")
    print(stamp(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"]))
