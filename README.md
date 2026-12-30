# crew

Agent skills that deliver GitHub issues as verified pull requests. They work in Claude Code, Codex and other agents that read `SKILL.md` folders.

| Skill | What it does |
| --- | --- |
| `deliver-with-verify #123` | One agent takes one approved issue to a pull request: its own worktree, test-first implementation, one two-axis review by read-only subagents, fixes, independent acceptance testing, evidence, CI. The agent that runs it writes the code itself. |
| `captain #5 #6 #7` | Manages several tickets from one conversation. Starts one worker per ticket in a Herdr terminal or a T3 Code thread, answers what the ticket already settles, takes the rest to the owner, and grades each pull request High, Medium or Low so the owner knows how closely to read it. |
| `crew-setup` | Run once per project. Writes the two files the other skills read their project facts from. |

The owner approves tickets, answers scope questions and merges. Nothing here merges or deploys.

## Install

Skills, for every agent on the machine:

```sh
npx skills add Sardor2/crew -g
```

The `code-reviewer` and `acceptance-tester` subagent definitions are not skills, so the skills CLI does not install them. Clone the repo and run `./install` for those. It links the skills too, which makes the clone the live copy: an edit there reaches every project at once.

```sh
git clone https://github.com/Sardor2/crew && cd crew && ./install
```

`./install` only creates symbolic links, under `~/.agents/skills`, `~/.claude/skills`, `~/.claude/agents` and `~/.codex/agents`. It leaves any file it did not create alone and says so. `./install --uninstall` removes the links.

### Needs

- [Matt Pocock's skills](https://github.com/mattpocock/skills): `implement`, `tdd` and `code-review`
- `git`, `gh` (signed in), Python 3.9 or newer
- For `captain` only: Herdr (`hc`) or T3 Code

## Set up a project

Run `crew-setup` in the project. It writes:

- `docs/agents/delivery.md` — the checks that define a verified change, the guides to read before writing code, when a change needs an acceptance tester and how a tester reaches each interface, and how to judge each risk cap.
- `docs/agents/crew.json` — worker names, the worker limit, required checks and the path patterns that cap a confidence grade. See [crew-json.md](skills/crew-setup/crew-json.md).

The skills also expect what a project usually has already: `AGENTS.md`, coding standards, and `docs/agents/sandboxes.md` describing how to prepare a worktree and run the app in isolation.

A project can add `docs/agents/reviewer.md` or `docs/agents/tester.md` for instructions the shared procedures lack. A project-level `code-reviewer` or `acceptance-tester` agent definition overrides the user-level one.

## Layout

```
skills/deliver-with-verify/   SKILL.md, pull-request.md, reviewer.md, tester.md
skills/captain/               SKILL.md, confidence.md, scripts/crew
skills/crew-setup/            SKILL.md, crew-json.md, templates/
agents/claude, agents/codex   subagent definitions
tests/                        python3 -m unittest discover tests
```

`scripts/crew` holds the mechanics (start a worker, list tickets, collect the facts a grade rests on, set the label) so the skill text holds only judgment. `crew grade-facts` reports the commit of this repo as `workflow_version`, which ties each graded pull request to the rules that verified it.
