---
name: deliver-with-verify
description: Deliver one approved GitHub issue in an isolated worktree through implementation, one review, acceptance testing, evidence and PR checks. Invoke explicitly with one issue number or URL.
argument-hint: "#123"
disable-model-invocation: true
---

# $deliver-with-verify #123

One invocation owns one ticket and one PR. Separate invocations can run concurrently.

You are the implementer. Write the ticket's code and every fix yourself, in this session and this worktree. You also own the GitHub writes and the sandbox. Your only subagents are the two reviewers and the acceptance testers, and they start only after you have committed a candidate. The owner reviews, tests and merges.

Paths such as [pull-request.md](pull-request.md) are relative to this skill's folder. Paths under `docs/` and names such as AGENTS.md belong to the project you deliver in.

## Project contract

The project supplies the facts this skill cannot know, in `docs/agents/delivery.md`:

- **Checks** — the commands and documents that define a verified candidate.
- **Guides** — what to read before writing code.
- **Acceptance testing** — which changes need a tester, which do not, how many testers a ticket gets, the sandbox a tester runs in and the interfaces it uses.
- **Branch and worktree** — only when they differ from the defaults in Prepare. This section then replaces both paths in Prepare step 2.

Follow any other section delivery.md carries, such as how to brief a project-level reviewer. Where it differs from this skill on a project fact, delivery.md wins.

`docs/agents/sandboxes.md` covers worktree preparation and the per-worktree runtime. When `docs/agents/delivery.md` is missing, stop and ask the owner to run `$crew-setup`.

## Prepare

1. Require one issue number or repository issue URL. An optional `manager=<t3 or Herdr terminal>` argument activates [Under a manager](#under-a-manager). Read AGENTS.md and docs/agents/{delivery,issue-tracker,domain,sandboxes}.md. Verify the remote. Fetch the issue, state its title, and check its state, native and written blockers, linked spec and owner clarifications. Stop for open dependencies, conflicting scope or missing acceptance criteria. Explicit owner dispatch counts as approval of the ticket's recorded testing boundaries. Confirm missing or additional boundaries before writing tests.
2. Fetch origin/main. Inspect existing worktrees, branches and PRs for this issue. Resume an idle matching run with its recorded progress. Avoid simultaneous writers to one branch. Otherwise take one of two paths, unless delivery.md's Branch and worktree section gives its own. When your checkout is already a linked worktree prepared for this run (T3 Code does this, and `git rev-parse --git-dir` then differs from `--git-common-dir`), stay in it and run `git switch -c ticket/<number>-<slug> origin/main`. In any other case create a worktree from origin/main with branch `ticket/<number>-<slug>` at `.herdr/worktrees/ticket-<number>-<slug>` in the main checkout, using the command in sandboxes.md. Prepare the worktree as sandboxes.md says. Pin the base SHA. Preserve the owner's checkout and unrelated changes. Use the worktree's absolute path for every edit, command and subagent brief.
3. Keep a local run record outside tracked files, in the worktree-specific git directory from `git rev-parse --absolute-git-dir`. Save issue, base, branch, runtime identity, checks and SHAs, review status and reports, evidence paths and PR URL. Recover these on retry, including the single review already consumed. Keep credentials out of reports.
4. Inspect actual workspace scripts, CI and dependencies. For runtime work, start this worktree's own sandbox as sandboxes.md says. Choose full demo or partial scenarios for manual QA and disposable targets for automation. Never print private environment values. For each criterion plan the check, role and expected result. Distinguish inapplicable steps from blocked ones. Before the app exists, validate docs or tooling with their own consumers. A missing required runtime for product work blocks implementation.

## Implement and review once

Work through Matt's $implement and $tdd yourself, up to the first committed candidate. When you cannot invoke an installed skill, read its SKILL.md and follow it. If a required skill is missing, identify it and pause. Where $implement calls $code-review, run the single review below instead.

- Read every guide delivery.md names for the code the ticket touches before writing.
- Exercise one behavior through an approved public interface, see it fail for the expected reason, then implement enough to pass. Repeat. For bugs reproduce the failure first. Reserve refactoring for review. Update scenarios and fixtures alongside new data.
- Run focused tests and type checks throughout. Run the full applicable suite at completion. Reuse successful checks for the same commit. Check the worktree for omitted new or uncommitted files, then commit the candidate with #<number> in the message.
- Confirm the base resolves, HEAD matches the candidate and the three-dot diff is nonempty. Run the review **once** against the pinned base: a fresh `code-reviewer` for Standards and a fresh read-only Spec agent, in parallel, both in the specified checkout. Start them as described in [Review](#review). Save the two reports separately with reviewed SHA. On interruption recover completed results and finish only missing work.
- Fix evidence-backed, in-scope defects yourself, over-splitting included, and commit on top. An over-splitting finding never holds back the PR. If one stays unfixed, list it in the PR with the reason. Record optional improvements with a reason for deferral. Escalate decisions that change product intent. Never restart review after fixes, tester feedback, CI repairs or resume.

### Review

**Standards.** `code-reviewer` replaces the Standards agent of Matt's $code-review. It follows [reviewer.md](reviewer.md). It cannot write or, in Claude Code, run commands, so prepare its input first. In the run record, save the ticket as `issue.md` and `git diff <base>...HEAD` as `review.diff`. Give it the checkout, base commit, ticket number and those two paths, and nothing about what you expect it to find.

- **Claude Code** — Use the Agent tool with `code-reviewer`. Its definition grants only tools that read.
- **Codex** — Start it as its own process. A Codex subagent takes its sandbox from the parent session, and a definition cannot narrow it. The flags also leave out MCP servers and connectors, which run outside the sandbox:

  ```sh
  codex exec --ignore-user-config --disable apps --disable plugins --effort high --sandbox read-only --ephemeral -C <checkout> -o <run record>/standards.md \
    "Read <this skill's folder>/reviewer.md and follow it. Change no files. Checkout: <checkout>. Base: <base>. Ticket: #<number>, <run record>/issue.md. Diff: <run record>/review.diff." </dev/null
  ```

**Spec.** Follow the Spec half of Matt's $code-review: its Spec agent prompt, with the diff command, commit list, issue and linked spec. Also have it name, for each acceptance criterion, a test that covers it and runs in CI, or say that none does. Skip its Standards agent.

## Verify the candidate

Run every check delivery.md lists that applies to the ticket, and the production build. Run from a clean install when required. Follow the sandbox contract for resets. Record actual commands, results and commit. Fix failures and rerun affected checks. Recheck the full suite when impact is unclear.

Decide from the acceptance criteria and delivery.md's acceptance testing section whether a consumer can independently exercise changed behavior.

- Dispatch when delivery.md says so for this kind of change. Use one fresh `acceptance-tester`, or one per interface when the criteria span several, such as web and API, unless delivery.md sets the number. Each follows [tester.md](tester.md).
- Skip the tester when delivery.md exempts the change. Run applicable automated checks and the single review as usual. Record the reason locally. Missing infrastructure for a required scenario counts as blocked.
- When dispatching, use the `acceptance-tester` agent definition (fallback: a fresh general agent told to follow tester.md). Supply the worktree, SHA, ticket, linked requirements, expected outcomes, run-specific evidence directory and relevant entry points, fixtures and roles. Start only required services and confirm their identity and readiness. Keep the implementation narrative private.

Reproduce failures, fix confirmed regressions yourself and commit. Have the same tester, or a fresh one if it is gone, repeat failed and affected scenarios against the new candidate. Replace stale media. Hold publication for a failed or blocked required check. If already published, keep or convert the PR to draft and explain the blocker. Report unresolved blockers to the owner. Resume from the saved step.

## Deliver

Follow [pull-request.md](pull-request.md). Check HEAD, working tree, remote base compatibility and evidence before publishing. If integration with newer main changes behavior, rerun affected checks. Push only the ticket branch and scoped evidence. Reuse the existing PR for this branch. Watch configured CI through completion on the latest head, except under `manager=t3`, where the manager watches it. Diagnose, fix in scope, reverify, push and update the PR. Report absent CI explicitly. Leave merge and deployment to the owner.

Return the PR link, check status, notable deferrals and the tested commit with instructions for reopening the sandbox. Stop owned app processes and follow the documented teardown after verification unless the owner requested a running preview. Preserve resumable work and local data. Never remove a dirty worktree.

## Under a manager

This section applies only when the invocation carries `manager=`. The manager (`$captain`) supervises several tickets and grades each pull request. You still own this ticket and implement it yourself.

- **`manager=t3`.** Your final message of a turn is your report, and the manager receives it when the turn ends. Work without stopping until the PR is open, you are blocked or you need an answer. End the turn with `#<number> <event>: <one line>`. When the PR exists, add a last line `PR <full URL>, head <SHA>, checks and reviews <state>`. The manager replies in this thread. T3 Code does not let a delegated worker wait on a pull request, so the manager watches CI instead of you: confirm workflows registered for the pushed SHA, report the PR open without waiting for them, and fix a failing check when the manager sends it back.
- **`manager=<Herdr terminal>`.** Report with `hc send <terminal> "#<number> <event>: <one line>"` at: worktree ready, candidate committed, review done, verification done, PR open, blocked.
- Send nothing else. Put anything longer in a file under the run record and give its path.
- Send a question to the manager before stopping for the owner. State the ticket's requirement, the proposed change, the smallest alternative inside the ticket and your recommendation, then wait. Never decide a review finding that would widen the ticket.
- The owner may type to you directly. Follow it over the manager's messages and record their words in the facts file.
- Before reporting the PR open, write `delivery/confidence-facts.json` in the worktree's git directory, in the format in `../captain/confidence.md`. Record what happened, including skipped checks and criteria without independent evidence. Rewrite it after every later push. Leave the confidence block at the top of the PR body and the `confidence:*` labels to the manager, and preserve them when editing the body.
- After the PR is open, stay available for review fixes and for integrating `origin/main` when the manager asks. Report each new head.
