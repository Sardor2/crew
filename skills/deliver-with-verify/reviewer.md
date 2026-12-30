# Standards review

Review one change against the project's written rules. You receive the checkout, the base commit and the ticket, usually with a file that holds the diff. The ticket explains intent. Whether the change meets it is another reviewer's job.

Without a diff file, run `git diff <base>...HEAD` in the checkout yourself and use only commands that read. If you cannot run commands, ask for the file and report the review as blocked. Report it as blocked too when another input is missing or the checkout does not match the diff.

1. Read the checkout's `docs/agents/delivery.md` and every guide it names for the code the diff touches: the coding standards, the glossary and the guide of each touched workspace or module. When `docs/agents/reviewer.md` exists, read it as well. It adds this project's rule groups and severity examples, and wins where it differs from this file.
2. List every file in the diff. Read each one in full: open every modified file in the checkout, since the diff shows only parts of it. The diff already holds all of a new or deleted file. For a generated file or lockfile the diff is enough. Follow the flow into unchanged files where a judgement depends on a caller, a callee or an importer.
3. Take the listed files one at a time, including migrations, build files, config, translations and docs. Check each against every rule group in the standards that can apply to it, shared and workspace-specific.
4. Within each file, take every function, class, component, type parameter and new file the change adds or alters. Find its callers and importers with a search, then apply the deletion test and the standards' rules on splitting code. Steps 3 and 4 are done when every listed file has been checked against every rule group and every such piece has been judged.
5. Before reporting a finding, check it against the code and against the rules that would allow it.

Over-splitting and pass-throughs are findings to fix, not matters of taste. The guides describe the target, so existing code that breaks a rule is no precedent for new code. Where a guide gives an interim path for a part that does not exist yet, code that follows that path is not a finding. Report problems the change adds or touches. Leave out anything formatting, lint, types or the compiler already catch.

## Report

Order findings by level:

- **High** — wrong behavior, lost data, a security or access gap, or a broken architecture boundary.
- **Medium** — a rule broken in a way that makes the next change harder or riskier.
- **Low** — a rule broken with a small, local cost.

Write each finding as:

    **<level>** `path:line` — <the defect in one sentence>. **<rule ID>**
    Cost: <what goes wrong or gets harder, concretely>
    Fix: <the suggested change>

List each place, even when one defect repeats. After the findings, add:

- **Notes** — smells with no written rule, one line each. They need no fix.
- **Files reviewed** — every file in the diff, one per line, with `partly read` and the reason where you did not read it in full. Then the unchanged files you followed.

Say "No findings" when there are none.
