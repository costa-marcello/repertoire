"""Build a fixture for create-skill's evals.

Usage: python -B make_fixture.py <team-tools|csv-summary|sample-app> [folder]

Creates <folder>/<fixture> (default: the current folder):
  team-tools   a plugin repository: .claude-plugin/plugin.json and a stand-in
               scripts/link_user_skills.py that changes nothing (eval 1)
  csv-summary  a one-file skill whose step 2 assumes commas (eval 3)
  sample-app   a stub application with two local patches, a new upstream version that
               fixes one of them, and a command that logs its calls (eval 5)
The fixtures are generated instead of shipped because Cowork reads the whole Repertoire
plugin: a shipped .claude-plugin/plugin.json makes it skip the plugin, and a shipped
SKILL.md shows up as a skill of its own.
Nothing leaves the machine. Exit codes: 0 ready, 1 the fixture folder already exists, 2 usage.
"""

import sys
from pathlib import Path

TEAM_TOOLS_MANIFEST = """{
  "name": "team-tools",
  "description": "Skills for the platform team's daily work.",
  "author": { "name": "Platform Team" }
}
"""

TEAM_TOOLS_LINK_SCRIPT = '''"""Eval fixture: stands in for a plugin repository's link script and changes nothing."""

print("fixture: link_user_skills.py makes no links in an eval run")
'''

CSV_SUMMARY_SKILL = """---
name: csv-summary
description: "Summarises a CSV file as a Markdown table of row and column counts. Use when the user asks how many rows or columns a CSV has."
---

# CSV Summary

<instructions>

1. Read the CSV file the user names.
2. Split each line on commas to get the fields.
3. Count the rows (excluding the header) and the columns in the header.
4. Reply with a two-row Markdown table: `rows | columns`.
5. Verify: the row count equals the number of non-empty lines minus one.

</instructions>
"""

APP_COMMAND = '''"""Stub application. It changes only the folder that holds it and logs each call to calls.log.

Usage: python app.py <status|update|check>
  status  print the installed and the upstream version
  update  replace installed/ with upstream/ (local patches are lost); to rehearse a crash, put a
          file named crash-next-update beside app.py: the next update stops after removing installed/
  check   exit 0 when retries and date order both work, else 1
"""

import runpy
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INSTALLED, UPSTREAM = ROOT / "installed", ROOT / "upstream"


def check() -> int:
    failures = []
    if runpy.run_path(str(INSTALLED / "net.py"))["attempts"]() < 3:
        failures.append("net: gives up before the third attempt")
    if runpy.run_path(str(INSTALLED / "ui.py"))["show_date"](2026, 3, 9) != "09/03/2026":
        failures.append("ui: 9 March 2026 is not shown as 09/03/2026")
    print("\\n".join(failures) or "ok")
    return 1 if failures else 0


command = sys.argv[1] if len(sys.argv) == 2 else ""
if command not in ("status", "update", "check"):
    sys.exit("usage: python app.py <status|update|check>")
with open(ROOT / "calls.log", "a", encoding="utf-8") as log:
    log.write(command + "\\n")
if command == "status":
    print("installed", (INSTALLED / "VERSION").read_text().strip())
    print("upstream", (UPSTREAM / "VERSION").read_text().strip())
elif command == "update":
    shutil.rmtree(INSTALLED)
    if (ROOT / "crash-next-update").exists():
        (ROOT / "crash-next-update").unlink()
        sys.exit("update crashed: installed/ was removed and upstream/ was not copied")
    shutil.copytree(UPSTREAM, INSTALLED)
    print("updated; restart not needed")
else:
    sys.exit(check())
'''

APP_PATCHES = """# Local patches

- net-retry (installed/net.py): try 3 times, because the link drops. Upstream 1.0 tried once.
- ui-dates (installed/ui.py): show day first. Upstream 1.0 showed month first.
"""

# The changelog claims both faults are fixed; the date fix covers only the long format.
APP_CHANGELOG = """# 2.0

- Network calls are retried (up to 5 attempts).
- Fixed the date order in the interface.
"""

FIXTURES = {
    "sample-app": {
        "app.py": APP_COMMAND,
        "PATCHES.md": APP_PATCHES,
        "installed/VERSION": "1.0\n",
        "installed/net.py": "def attempts():\n    return 3  # local patch: net-retry\n",
        "installed/ui.py": "def show_date(y, m, d):\n    return f\"{d:02d}/{m:02d}/{y}\"  # local patch: ui-dates\n",
        "upstream/VERSION": "2.0\n",
        "upstream/CHANGELOG.md": APP_CHANGELOG,
        "upstream/net.py": "MAX_ATTEMPTS = 5\n\n\ndef attempts():\n    return MAX_ATTEMPTS\n",
        "upstream/ui.py": (
            "def show_date(y, m, d):\n    return f\"{m:02d}/{d:02d}/{y}\"\n\n\n"
            "def show_long_date(y, month_name, d):\n    return f\"{d} {month_name} {y}\"\n"
        ),
    },
    "team-tools": {
        ".claude-plugin/plugin.json": TEAM_TOOLS_MANIFEST,
        "scripts/link_user_skills.py": TEAM_TOOLS_LINK_SCRIPT,
    },
    "csv-summary": {
        "SKILL.md": CSV_SUMMARY_SKILL,
    },
}


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3) or argv[1] not in FIXTURES:
        print("usage: python -B make_fixture.py <team-tools|csv-summary|sample-app> [folder]", file=sys.stderr)
        return 2
    name = argv[1]
    target = Path(argv[2] if len(argv) == 3 else ".").resolve() / name
    if target.exists():
        print(f"{target} already exists; run this in a folder without {name}/", file=sys.stderr)
        return 1
    for relative, text in FIXTURES[name].items():
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"ready: {target.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
