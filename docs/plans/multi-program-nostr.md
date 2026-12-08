# Progress Hub for Bitcoin builder programs, with Nostr

## Context

The Progress Hub works today for one program: OSGuild's Genesis cohort, with GitHub-hosted Markdown files. The idea is to turn it into a hub that Bitcoin education programs can run for their own participants, such as the Btrust Builders pathway, with Nostr as the back end.

## My take

**Yes, it's a strong fit, and most of the hard part already exists.** The core loop has nothing OSGuild-specific in it:

1. Participants write a structured weekly update.
2. The bot checks it and flags who needs help.
3. A mentor sees it early and gets drafted help from a local model.

Only three things are hard-coded to Genesis:
- the pathway: `PATHWAY` in `hub.py`
- the role names: Spartan and Sentinel, in `models.LEVELS`, the UI and the system prompt
- the storage: `load_roster()` reads Markdown from a git repo

Nostr suits Bitcoin programs for three reasons:
- **Login:** a builder logs in with a key, with no account to create.
- **Portable record:** their progress record and credentials leave the program with them.
- **Culture:** it's the stack these communities already use, including zaps.

**Three things decide whether this works. Get them wrong and it harms the people it's meant to help.**

1. **Weekly reports must not go on public relays.** Reports hold blockers, struggles and "stalled" weeks. On Nostr, deletion is only a request (NIP-09), so anything published is effectively permanent and public.
   - Reports stay private: on a program-run relay with authentication (NIP-42) and private groups per cohort (NIP-29).
   - Only things a builder opts into go public, such as badges (NIP-58) and merged PRs.
   - "Flags are not scores" has to hold here too.
2. **Key management is the biggest onboarding risk.** A newcomer who loses their nsec loses their record.
   - Support browser signers (NIP-07) and remote signers (NIP-46).
   - Keep the GitHub and Markdown path working, so Nostr is an addition and not a gate.
3. **The Hub needs a "source" seam.** Everything downstream works on the `Contributor` / `MonthFile` / `WeekEntry` models in `models.py`, so a Nostr source only has to produce those. The analysis, flags, Hub pages and MiMo answers stay unchanged.

**Recommendation:** build it in three milestones.
- **First two milestones (in scope for this plan):**
  - Make the Hub multi-program.
  - Add Nostr identity and opt-in badges. This is low-risk, public by design, and gives builders something portable straight away.
- **Third milestone (designed here, built after a pilot):** move reports onto Nostr, with private relays.

---

## Milestone 1: Multi-program Hub (build now)

The Hub needs this to host a second program, with or without Nostr.

**`program.yaml`** at the repo root. If the file is missing, the built-in OSGuild Genesis defaults apply, so nothing changes for OSGuild.
```yaml
id: genesis
name: OSGuild Genesis
roles: { participant: Spartan, participants: Spartans, mentor: Sentinel }
levels: [sentinel, spartan, adventurer]
mentor_levels: [sentinel]
cohorts:
  - { id: cohort-01, name: "Genesis · Cohort 01", start: 2026-11-16 }
pathway: [Set up, Read, Claim, Build, Review, Merge]   # one stage per week
plan_categories: { "Technical Development": technical, ... }
week_sections: [Accomplished, Repositories, "Issues & PRs", Learned, Blockers, Support Needed, Next Week]
accent: "#5FCB7E"            # optional branding
```

**Changes**
- **New `src/progress_bot/program.py`:**
  - A `Program` dataclass, plus `load_program(root)` with validation.
  - `Program.default()` reproduces today's constants from `models.py` (`LEVELS`, `CATEGORIES`, `WEEK_SECTIONS`) and `hub.PATHWAY`.
- **`parser.py`:** `parse_profile`, `parse_month`, `load_contributor` and `load_roster` take a `program`, defaulting to `Program.default()`. Levels, categories and sections come from it.
- **`validate.py`:** same change. Mentor checks use `program.mentor_levels`, not the literal `"sentinel"`.
- **`hub.py`:**
  - `HubSettings` gains `program`.
  - `PATHWAY`, "Genesis pathway stages", `"sentinel"` checks and the cohort name all come from it.
  - `/api/meta` returns `program`, `roles` and `accent`.
- **`server.py`:** `SYSTEM_PROMPT` becomes a template, filled in with the role names.
- **`cli.py`:**
  - `serve` reads `program.yaml`.
  - `--cohort` and `--start` still override it, or pick a cohort by id.
- **Front end (`hub/src`):**
  - Replace hard-coded "Spartan(s)" and "Sentinel" with `meta.roles.*`. This touches `App.tsx`, the pages, `How.tsx` and `Model.tsx`.
  - Set `--green` from `meta.accent`.
- **`scripts/demo_roster.py`:**
  - Add `--program builders`, which writes `demo-builders/` with a generic "Bitcoin Builders Pathway (demo)".
  - Its pathway is different (for example Setup, Bitcoin Core basics, Review club, First PR, Mentored review, Ship), and the roles are Builder and Mentor.
  - It's clearly labelled as sample data, not any real program's curriculum.
- **Tests (`tests/test_program.py`):**
  - Default program equals today's behaviour.
  - A custom program with different sections passes and fails validation correctly.
  - The Hub labels and pathway follow the program.

## Milestone 2: Nostr identity and opt-in badges (build now)

Nothing private is ever published in this milestone.

- **Profile fields:** `nostr: npub1…` (optional), `nip05: name@domain` (optional), and `badges: true` (an explicit opt-in to public awards). Parsed in `parser.py` and checked in `validate.py`.
- **Dependency:** a new optional extra, `nostr = ["nostr-sdk>=0.39"]`. These are the maintained rust-nostr Python bindings, used for keys, signing and relay clients.
- **New `src/progress_bot/nostr.py`:**
  - Convert npub to hex and back.
  - Verify NIP-05 by fetching `https://domain/.well-known/nostr.json` (cached).
  - Build and sign NIP-58 events: badge definitions (kind 30009, from the program key) and badge awards (kind 8, `p`-tagging the builder).
  - Fetch existing awards from the relays.
- **`program.yaml` additions:**
  - `nostr: { relays: [...], program_npub: npub1… }`
  - `badges:` a list of `{ id, name, description, image, rule }`. Rules are computed by the existing analysis, with no new logic:
    - `pathway_stage_reported: Claim`
    - `objective_done: C2`
    - `first_merged_pr`
    - `pathway_complete`
- **New `progress-bot badges` command:**
  - By default it's a dry run: it lists who is eligible and prints the unsigned events.
  - `--publish` signs with `NOSTR_PROGRAM_NSEC` or a NIP-46 bunker URL from the environment, and sends to the configured relays.
  - It skips anyone without both `nostr:` and `badges: true`.
- **Hub:**
  - The Spartan page shows the npub, a NIP-05 tick, and a Badges card (earned vs awarded).
  - `/api/spartans/<login>` gains `nostr` and `badges`.
- **Tests (`tests/test_nostr.py`):**
  - npub round-trip.
  - Badge rules against the fixture repo.
  - Event shape and tags.
  - Signatures verify.
  - Opt-out builders are never included.
  - The relay is mocked.

## Milestone 3: Reports over Nostr (design now, build after a pilot)

- **Relay:** each program runs one relay, using khatru with relay29 or strfry. Each cohort is a private, closed NIP-29 group, and reads require NIP-42 authentication. Content stays inside the program.
- **Events:**
  - The month plan and each weekly report are addressable events (custom kinds from the 30000–39999 range, chosen against the NIP registry).
  - `d` tag: `<program>/<cohort>/<YYYY-MM>` for the plan and `<program>/<cohort>/<YYYY-Www>` for a week.
  - `h` tag: the group.
  - Content: the same Markdown as today, so `parse_month` is reused as-is.
- **New `NostrSource` (`sources/nostr.py`):** subscribes, caches in SQLite, and produces `Contributor` objects. `load_roster` becomes `Source.load()`, with `FilesSource` (today's behaviour) and `NostrSource` behind it.
- **Writing:**
  - A new "Write my week" page in the Hub signs with NIP-07 or NIP-46.
  - `progress-bot week --nostr` does the same from the command line.
  - Validation runs before signing, and again as a relay write policy.
- **Mentors:** replies go as NIP-17 private DMs. An acknowledgement replaces the PR approval.
- **Later:** zaps for help and bounties (NIP-57), NIP-34 repository and patch events as evidence, and cross-program credentials.

## Verification (Milestones 1–2)

- `uv run ruff check`, `ruff format --check`, `pyright` and `pytest` all pass. The existing 61 tests stay green, plus the new ones.
- `uv run progress-bot --root demo validate` still reports 0 errors. The new `demo-builders` program validates under its own sections.
- Run the Hub with `--root demo-builders`. In the browser, check that the roles, pathway, accent and MiMo answers say "Builder" and "Mentor" with no "Spartan" left over. Then re-check the Genesis demo is unchanged.
- Badges:
  - Run `progress-bot badges` as a dry run on the demo and check the eligible list against the Hub.
  - Publish only to a local relay (`nak serve` on localhost). Read the events back and verify their signatures.
  - Don't publish to any public relay without your go-ahead.
- Run `pnpm build` and check the Spartan page's Badges card.
