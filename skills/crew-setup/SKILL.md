---
name: crew-setup
description: Write or update a project's delivery contract (docs/agents/delivery.md and docs/agents/crew.json) so $captain and $deliver-with-verify can run in it. Invoke explicitly, once per project.
disable-model-invocation: true
---

# $crew-setup

`$deliver-with-verify` and `$captain` are shared across projects. They read every project fact from two files. Write those files from what the project already says, and ask the owner only for what it does not say.

1. **Read the project.** AGENTS.md and CLAUDE.md at every level, the coding standards, the glossary, docs/agents/, the package or build scripts, CI workflows, the migration folder and any release or testing spec. Done when you can name, with the file that says so, the command for each check, the guides for each workspace, the interfaces a consumer uses and where migrations live.
2. **Find old copies.** Look for `captain` and `deliver-with-verify` skill folders, `code-reviewer` and `acceptance-tester` agent definitions, `scripts/crew` and `docs/agents/{reviewer,tester}.md` in the project. They hold facts to carry over: check lists, tester dispatch rules, worker names, cap patterns and cap rules, review rule groups. Done when every project-specific sentence in them has a place in step 3 or is covered by the shared skills.
3. **Write `docs/agents/delivery.md`** from [templates/delivery.md](templates/delivery.md). Keep each section. Replace every placeholder with this project's fact and delete lines that do not apply. Point at existing documents instead of copying them.
4. **Write `docs/agents/crew.json`** from [templates/crew.json](templates/crew.json). Keep a key only when the project differs from its default. Every cap named here needs its rule in delivery.md's Caps section. [crew-json.md](crew-json.md) defines each key.
5. **Check `docs/agents/sandboxes.md`** covers creating and preparing a ticket worktree and starting, using and stopping its runtime. Tell the owner what is missing. Write it only when they ask.
6. **Prove it.** Run `../captain/scripts/crew status` from the project checkout. Done when it prints tickets or "no ticket workers or ticket worktrees" without an error.
7. **Remove the old copies** found in step 2 and update AGENTS.md and CLAUDE.md lines that point at them, when the owner confirms. Keep project `docs/agents/reviewer.md` and `tester.md` only for instructions the shared reviewer.md and tester.md lack, cut down to those.

Show the owner both files and the list of removals before committing. Commit on a branch, never on the default branch.
