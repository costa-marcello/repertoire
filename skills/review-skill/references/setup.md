# Setup

review-skill runs on its own, but its automated checks come from create-skill's scripts. Install both skills together so the validator is found next to this skill.

Every install step below downloads packages. The review itself downloads nothing (it only looks up official sources for M14, and built-ins that do the same job), so review-skill offers these steps and the user runs them.

## Install both skills

The Repertoire plugin installs both, side by side, in Claude Code and in Cowork:

- **Claude Code:** run `/plugin marketplace add costa-marcello/repertoire`, then `/plugin install repertoire@repertoire`.
- **Cowork:** open Customize > Plugins, choose Add marketplace, and enter `costa-marcello/repertoire`.

To install only these two skills in Claude Code, without the plugin:

```bash
npx skills add costa-marcello/repertoire -s create-skill -s review-skill
```

## Where the validator is looked up

SKILL.md step 2 lists the folders, in order. The first, beside review-skill, resolves inside the plugin cache and through a linked repository checkout. The last, a Glob, finds the plugin copy a cloud session syncs; its `*` also matches a `repertoire:create-skill` folder.

These folders locate create-skill only. review-skill reads its own files relative to its folder (`${CLAUDE_SKILL_DIR}`, or the one its Skill folder ground rule finds), never through an install location, because plugin installs and Cowork keep it elsewhere (M11).

Check an install by listing the folder that was found:

```bash
ls '<dir>'
```

It should list `quick_validate.py` and `security_scan.py`.

## Python and PyYAML

The scripts need Python 3 and PyYAML. Use `python`, or `python3` where `python` is not on the path (on Windows, `python3` may be the Microsoft Store stub):

```bash
python -m pip install pyyaml
```

quick_validate exits 3 when PyYAML is missing.

## gitleaks (secret scan)

security_scan uses gitleaks for the secret scan and exits 3 when it is missing. Install it for your OS:

| OS | Command |
|----|---------|
| macOS | `brew install gitleaks` |
| Windows | `winget install gitleaks`, or `scoop install gitleaks` |
| Linux | Download the `linux_x64` (or `linux_arm64`) tarball from https://github.com/gitleaks/gitleaks/releases, extract it, and put `gitleaks` on the path |

For Linux, after downloading the tarball from the releases page:

```bash
tar -xzf 'gitleaks_<version>_linux_x64.tar.gz' gitleaks && sudo mv gitleaks /usr/local/bin/
gitleaks version
```

## Commands

With `<dir>` set to the absolute path of the folder found above, `<target>` set to the skill folder under review, and each placeholder kept inside its single quotes (on Windows, run these with the Bash tool, which is Git Bash, or with PowerShell, where they run unchanged):

```bash
python '<dir>/quick_validate.py' '<target>' [--portable | --local]
python '<dir>/security_scan.py' '<target>' --verbose --no-marker
```

SKILL.md, Platform targets, says when to add `--portable` or `--local`.

`--no-marker` keeps security_scan from writing its pass marker into the target, which review-skill relies on in every mode. security_scan ends with `RESULT secrets=<n> leads=<n>`; exit 1 or 2 means secrets only when that line shows `secrets` above 0.

## Manual fallback

When create-skill is not installed, or a script exits 3, review-skill applies `rules.md` by hand: it walks every rule, quotes the evidence for each finding, and reads the bundled files for secrets. The report then says "automated checks: not run" with the reason, so the reader knows the definitive checks were done by reading rather than by the validator.
