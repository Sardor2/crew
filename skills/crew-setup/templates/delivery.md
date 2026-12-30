# Delivery in <project>

Project facts for `$deliver-with-verify` and `$captain`. The workflow itself lives in those skills.

## Checks

A candidate is verified when each of these passes on its commit. Record each under the name given here.

- `<name>` — `<command>` · <when it applies, or "always">
- <or: the applicable checks in [<release or testing spec>](<path>)>

<Which checks CI runs and which run only locally.>

## Guides

Read before writing or reviewing code:

- [CODING_STANDARDS.md](../../CODING_STANDARDS.md) and [<glossary>](<path>) — always
- [<workspace guide>](<path>) — for changes under `<folder>`
- <both of two guides for a change that crosses them, such as an API contract>

## Acceptance testing

Dispatch a tester for: <kinds of change a consumer can exercise, e.g. UI flows, public APIs, background jobs, CLI commands, developer tooling, a migration whose ticket requires proving a data transformation>.

Skip the tester for: <kinds of change with no separate consumer scenario, e.g. internal refactoring, pure business logic, documentation, schema-only changes>.

Testers: <one for the whole ticket, or one per interface. Whether a tester shares the worker's runtime or starts its own, and what a handoff to it names.>

Interfaces:

- **<interface>** — <how a tester reaches it: entry point, roles and logins, fixtures, the tool to drive it>

## Caps

How the manager judges each cap in [crew.json](crew.json):

- `<cap name>` — a cap when <the change really carries the risk>. <What merely matches by name> is not.

## Manager

<What `$captain` must do in this project beyond the shared skill: which model and effort each kind of ticket gets, which runtime to prefer, what to record for each handoff, what a dispatch message must never carry. Delete this section when there is nothing.>

## Parallel work

<What two running tickets must not both do, e.g. add a migration. Delete this section when nothing clashes.>

## Branch and worktree

<Only when they differ from `ticket/<number>-<slug>` at `.herdr/worktrees/ticket-<number>-<slug>`. Otherwise delete this section.>
