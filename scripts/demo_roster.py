"""Write a demo Genesis cohort into demo/contributors/, in the real file format.

    uv run python scripts/demo_roster.py
    uv run progress-bot --root demo validate
    uv run progress-bot --root demo serve --cohort "Genesis · Cohort 01" --start 2026-11-16

Everything here is invented sample data for trying the Hub. Real contributors
live in contributors/.
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "demo"

MENTORS = {
    "mo-sentinel": "Molly Hart",
    "sam-sentinel": "Samuel Brooks",
}

PLAN = {
    "Technical Development": [
        ("T1", "Map the Architect v2 repo with `architect map`"),
        ("T2", "Run the test suite locally"),
    ],
    "Open-Source Contributions": [
        ("C1", "Claim one good-first-issue"),
        ("C2", "Open a first PR for the claimed issue"),
    ],
    "Community Participation": [
        ("P1", "Post my weekly plan in #genesis"),
        ("P2", "Review one PR from another Spartan"),
    ],
}

REPO = "osguild-labs/architect"


def pr(n: int, tag: str = "") -> str:
    return f"{f'[{tag}] ' if tag else ''}https://github.com/{REPO}/pull/{n}"


def issue(n: int, tag: str = "") -> str:
    return f"{f'[{tag}] ' if tag else ''}https://github.com/{REPO}/issues/{n}"


def week(
    did: list[str],
    *,
    links: list[str] | None = None,
    learned: list[str] | None = None,
    blockers: list[str] | None = None,
    support: list[str] | None = None,
    nxt: list[str] | None = None,
) -> dict[str, list[str]]:
    return {
        "Accomplished": did,
        "Repositories": [REPO] if links else [],
        "Issues & PRs": links or [],
        "Learned": learned or [],
        "Blockers": blockers or [],
        "Support Needed": support or [],
        "Next Week": nxt or [],
    }


W47, W48, W49, W50 = "2026-11-16", "2026-11-23", "2026-11-30", "2026-12-07"

SETUP = week(
    ["Joined #genesis and set up my dev environment", "Read the Architect v2 README"],
    learned=["How the pathway weeks fit together"],
    nxt=["Run `architect map` on the repo"],
)

# login: (name, mentor, languages, focus, done objective ids, {monday: week})
SPARTANS: dict[str, tuple[str, str, list[str], str, set[str], dict[str, dict[str, list[str]]]]] = {
    "tom-a": (
        "Thomas Archer",
        "mo-sentinel",
        ["Go"],
        "Architect v2 CLI",
        {"T1"},
        {
            W47: week(
                ["Set up Go and cloned the repo", "Started reading the CLI entry point"],
                learned=["How cobra commands are wired"],
                nxt=["Finish reading the code and run `architect map`"],
            )
        },
    ),
    "mattb": (
        "Matthew Bell",
        "mo-sentinel",
        ["Python", "TypeScript"],
        "Architect v2 parser",
        {"T1", "P1"},
        {
            W47: SETUP,
            W48: week(
                ["Ran `architect map` on the repo", "Posted my plan in #genesis"],
                learned=["Where the parser lives and how it is tested"],
                nxt=["Get the test suite running so I can claim an issue"],
            ),
            W49: week(
                ["Forked and cloned the repo again on a clean machine"],
                learned=["The fixtures use POSIX paths"],
                blockers=[
                    "Tests fail on Windows: path errors in fixtures",
                    "Not sure if WSL is OK for the pathway",
                ],
                support=["Can we pair for 20 minutes on the test setup?"],
                nxt=["Try WSL, then rerun the tests"],
            ),
        },
    ),
    "isaacs": (
        "Isaac Shaw",
        "mo-sentinel",
        ["Rust"],
        "Architect v2 indexer",
        {"T1", "T2", "P1"},
        {
            W47: SETUP,
            W48: week(
                ["Mapped the repo with `architect map`", "Got the tests passing locally"],
                learned=["How the indexer walks the tree"],
                nxt=["Shortlist good-first-issues"],
            ),
            W49: week(
                ["Read five open good-first-issues", issue(118)],
                links=[issue(118), issue(131)],
                learned=["Which parts of the indexer are least tested"],
                support=["Unsure which issue to claim; could my mentor suggest two?"],
                nxt=["Claim one issue and post a plan"],
            ),
        },
    ),
    "kwalsh": (
        "Kieran Walsh",
        "mo-sentinel",
        ["TypeScript"],
        "Architect v2 web docs",
        {"T1", "T2", "C1", "C2"},
        {
            W47: week(
                ["Set up the docs site locally"],
                learned=["How the docs build works"],
                blockers=["Docs build fails on Node 24"],
                nxt=["Pin Node 22 and retry"],
            ),
            W48: week(
                ["Claimed a docs issue", "Opened a draft PR"],
                links=[issue(102, "C1"), pr(140, "C2")],
                learned=["The docs style guide"],
                blockers=["CI is flaky on the link checker"],
                nxt=["Get CI green on my PR"],
            ),
            W49: week(
                ["Addressed the first round of review", "CI now passes"],
                links=[pr(140, "C2")],
                learned=["How maintainers use suggested changes"],
                blockers=["Review comments on my PR are unclear"],
                support=["Could we walk through the review on PR 140 together?"],
                nxt=["Finish the review and get the PR merged"],
            ),
        },
    ),
    "zoe-y": (
        "Zoe Young",
        "mo-sentinel",
        ["Python", "Go"],
        "Architect v2 parser",
        {"T1", "T2", "C1", "C2", "P1", "P2"},
        {
            W47: SETUP,
            W48: week(
                ["Mapped the repo and got tests passing", "Claimed issue 109"],
                links=[issue(109, "C1")],
                learned=["How the parser builds its symbol table"],
                nxt=["Open the PR for issue 109"],
            ),
            W49: week(
                ["Opened and merged my first PR", "Reviewed Amy's PR"],
                links=[pr(137, "C2"), pr(142, "P2")],
                learned=["How to split a change into small commits"],
                nxt=["Start Week 4: pick a second, larger issue"],
            ),
        },
    ),
    "amy-o": (
        "Amy Owens",
        "sam-sentinel",
        ["TypeScript", "Python"],
        "Architect v2 web UI",
        {"T1", "T2", "C1", "P1", "P2"},
        {
            W47: SETUP,
            W48: week(
                ["Mapped the repo with Architect v2 and shared my notes in #genesis"],
                learned=["How the web UI talks to the CLI"],
                nxt=["Claim a UI issue"],
            ),
            W49: week(
                ["Claimed issue 125", "Reviewed Hannah's first test PR"],
                links=[issue(125, "C1"), pr(144, "P2")],
                learned=["The component test setup"],
                nxt=["Open the PR for issue 125"],
            ),
        },
    ),
    "hgrant": (
        "Hannah Grant",
        "sam-sentinel",
        ["Python"],
        "Architect v2 tests",
        {"T1", "T2", "C1", "P1", "P2"},
        {
            W47: SETUP,
            W48: week(
                ["Got the test suite passing", "Posted my plan"],
                learned=["How pytest fixtures are shared"],
                nxt=["Claim a test-coverage issue"],
            ),
            W49: week(
                ["Wrote the first test for the issue I claimed", "Reviewed Fiona's PR"],
                links=[issue(127, "C1"), pr(144), pr(146, "P2")],
                learned=["How to write a parametrised test"],
                nxt=["Open the PR with the new tests"],
            ),
        },
    ),
    "chloe-e": (
        "Chloe Evans",
        "sam-sentinel",
        ["Go"],
        "Architect v2 CLI",
        {"T1", "T2", "P1", "P2"},
        {
            W47: SETUP,
            W48: week(
                ["Mapped the CLI package", "Tests pass locally"],
                learned=["How flags are parsed"],
                nxt=["Shortlist issues"],
            ),
            W49: week(
                ["Shortlisted two issues", "Reviewed David's draft PR"],
                links=[issue(111), issue(129), pr(148, "P2")],
                learned=["What makes an issue a good first one"],
                nxt=["Claim issue 129"],
            ),
        },
    ),
    "fiona-a": (
        "Fiona Allen",
        "sam-sentinel",
        ["Python", "Rust"],
        "Architect v2 indexer",
        {"T1", "T2", "C1", "P1"},
        {
            W47: SETUP,
            W48: week(
                ["Ran `architect map`", "Tests pass locally"],
                learned=["How the indexer caches results"],
                nxt=["Claim an indexer issue"],
            ),
            W49: week(
                ["Claimed an issue and opened a draft PR"],
                links=[issue(133, "C1"), pr(146)],
                learned=["How to profile the indexer"],
                nxt=["Get review on the draft PR"],
            ),
        },
    ),
    "dmason": (
        "David Mason",
        "sam-sentinel",
        ["Go", "Python"],
        "Architect v2 scheduler",
        {"T1", "T2", "P1", "C1"},
        {
            W47: SETUP,
            W48: week(
                ["Mapped the scheduler package"],
                learned=["How jobs are queued"],
                nxt=["Read the scheduler tests"],
            ),
            W49: week(
                ["Reading the scheduler module", "Opened a draft PR for a small fix"],
                links=[issue(120, "C1"), pr(148)],
                learned=["The retry logic in the scheduler"],
                nxt=["Turn the draft PR into a real one"],
            ),
        },
    ),
}

# A Spartan who started Week 4 early writes this week too.
EARLY: dict[str, dict[str, list[str]]] = {
    "zoe-y": week(
        ["Picked issue 151, a larger parser change", "Wrote a plan in the issue"],
        links=[issue(151)],
        learned=["How to scope a bigger change"],
        nxt=["Open a draft PR for issue 151"],
    ),
}


def week_md(monday: str, sections: dict[str, list[str]]) -> str:
    out = [f"## Week of {monday}", ""]
    for title, items in sections.items():
        out += [f"### {title}", ""]
        out += [f"- {item}" for item in items] or ["- None"]
        out.append("")
    return "\n".join(out)


def plan_md(month: str, done: set[str]) -> str:
    out = [f"# Plan — {month}", ""]
    for heading, objectives in PLAN.items():
        out += [f"## {heading}", ""]
        out += [f"- [{'x' if oid in done else ' '}] {oid}: {text}" for oid, text in objectives]
        out.append("")
    return "\n".join(out)


def profile_md(
    login: str, name: str, level: str, mentor: str | None, langs: list[str], focus: str
) -> str:
    mentor_line = f"mentor: {mentor}\n" if mentor else ""
    return (
        f"---\nname: {name}\ngithub: {login}\nlevel: {level}\n{mentor_line}"
        f"languages: [{', '.join(langs)}]\ninterests: [open source]\nfocus: {focus}\n"
        f"active: true\n---\n# {name}\n\nGenesis cohort 01. Demo data for the Progress Hub.\n"
    )


def main() -> None:
    contributors = ROOT / "contributors"
    if contributors.exists():
        shutil.rmtree(contributors)
    for login, name in MENTORS.items():
        folder = contributors / login
        folder.mkdir(parents=True)
        (folder / "profile.md").write_text(
            profile_md(login, name, "sentinel", None, ["Go", "Python"], "Mentoring Genesis 01"),
            encoding="utf-8",
        )
    for login, (name, mentor, langs, focus, done, weeks) in SPARTANS.items():
        folder = contributors / login
        folder.mkdir(parents=True)
        (folder / "profile.md").write_text(
            profile_md(login, name, "spartan", mentor, langs, focus), encoding="utf-8"
        )
        body = [plan_md("2026-11", done)] + [week_md(m, s) for m, s in weeks.items()]
        (folder / "2026-11.md").write_text("\n".join(body), encoding="utf-8")
        if login in EARLY:
            carried = set(done)
            text = plan_md("2026-12", carried) + "\n" + week_md(W50, EARLY[login])
            (folder / "2026-12.md").write_text(text, encoding="utf-8")
    for sub in ("templates",):
        src = ROOT.parent / sub
        if src.is_dir() and not (ROOT / sub).exists():
            shutil.copytree(src, ROOT / sub)
    print(f"Wrote {len(SPARTANS)} Spartans and {len(MENTORS)} mentors to {contributors}")


if __name__ == "__main__":
    main()
