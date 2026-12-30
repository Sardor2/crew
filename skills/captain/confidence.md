# Confidence grade

The grade tells the owner what to do before merging. The manager assigns it. A worker supplies facts and never grades its own work.

| Grade  | Owner action                                    | Requires                                                                                                                                             |
| ------ | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| High   | Merge. Reading is optional.                     | Every acceptance criterion independently verified on the PR head. Both reviews clear or fixed. Every required check passed and CI green on head. No cap. Nothing below applies.      |
| Medium | Read the listed files or try the listed step.   | A cap applies, files changed after testing, a deferral affects behavior, or an ambiguity was resolved by anyone during the run.                      |
| Low    | Read the code and run the listed manual checks. | A criterion lacks independent verification, a required check was skipped or blocked, scope grew beyond the ticket, or worker and reviewer disagreed. |

## Procedure

1. Run `crew grade-facts <number>` (`scripts/crew` in this skill's folder). Resolve every `blocks_grading` entry with the worker first. A missing facts file, a required check not reported as passed, CI that is not green, a draft or a conflict means no grade yet.
2. Treat `ceiling` as the highest grade allowed. Grade lower when the table says so. Never grade higher.
3. Check the worker's facts against the evidence instead of trusting them: open the PR body, the two saved review reports and the acceptance evidence named in the facts file. Each criterion needs one of these on `tested_sha`, or it lacks independent verification:
   - The acceptance tester's result.
   - Only when the skip rule in `$deliver-with-verify` exempts the ticket from acceptance testing: a test that passed in CI and that the Spec report confirms covers the criterion. A change to the test after that review voids the confirmation. Judge the exemption from the ticket yourself. A required tester that was blocked or never started is not one.
4. Judge the flagged caps. A cap flags paths by pattern, so decide whether the change really carries the risk the cap is named for:
   - `workflow_paths`: always a cap. These files change how every later pull request is verified.
   - Every other cap comes from the project's `docs/agents/crew.json`. Judge it by the rule for that cap in `docs/agents/delivery.md`. Without a rule there, it is a cap when the change alters the behavior the cap is named for, and not when a file only matched by name or the keyword sits in an additive or unrelated clause.
5. An owner steer recorded in the facts does not lower the grade by itself. Grade what resulted from it.
6. Write the block below at the very top of the PR body with `gh pr edit --body-file`, keeping the rest unchanged. Replace an earlier block. Then run `crew label <number> <grade>`.
7. Tell the owner the grade, the reason and the full PR URL.

## PR block

    > **Confidence: Medium** — read 2 files, try 1 step · graded at `<head sha>`
    > Why not higher: <one line per reason>
    > Read: `<path>` (<what to look for>)
    > Try: <one manual step and the expected result>

For High, write only the first line, ending "merge when ready". Name specific files and steps. A grade at a SHA other than the PR head is void.

## Worker facts file

The worker writes `<worktree git dir>/delivery/confidence-facts.json` before reporting its pull request open, and rewrites it after every later push:

    {
      "ticket": 7,
      "tested_sha": "<commit all results below apply to>",
      "criteria": [
        {"id": "AC1", "verified_by": "acceptance-tester | reviewed CI test | integration test | e2e | none", "evidence": "<path or link>"}
      ],
      "reviews": {
        "standards": {"report": "<path>", "findings": 0, "fixed": 0, "open": []},
        "spec": {"report": "<path>", "findings": 0, "fixed": 0, "open": []}
      },
      "checks": [{"name": "<the check as delivery.md names it>", "result": "pass | fail | skipped | blocked", "reason": ""}],
      "deferrals": [{"item": "", "affects_behavior": false, "reason": ""}],
      "decisions": [{"question": "", "answered_by": "ticket | manager | owner", "answer": ""}],
      "owner_steers": ["<what the owner typed to the worker, in their words>"],
      "scope_changes": ["<anything delivered beyond or short of the ticket>"],
      "workflow_version": "<output of crew version>"
    }

Use `reviewed CI test` only when every condition in step 3 holds. Give the test's file and name as its evidence.

Name each check exactly as `docs/agents/delivery.md` does. `crew grade-facts` matches the project's required checks by name.
