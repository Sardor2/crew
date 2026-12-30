# Evidence and pull requests

Review media for secrets and personal data. Use only fictional accounts and clean captures. Prefer one screenshot per meaningful state and short GIFs or videos for transitions. Omit redundant captures.

Publish selected files to the same repository's pr-evidence branch under issue-<number>/<tested-sha>/<run-id>/. Use a temporary isolated checkout or clone, seeded from the latest evidence tip. If absent, create an empty orphan branch in that temporary clone. Stage only approved files under this run's path. Keep application history and media separate. Reuse identical existing uploads on retry. Push normally. If another run wins, fetch the new tip and replay just this run's files, checking for path conflicts. Never force push. Verify the published paths and link to the immutable evidence commit using `https://github.com/<owner>/<repo>/blob/<evidence-sha>/<path>`, with the owner and repo from `gh repo view --json nameWithOwner`. Skip the evidence branch for changes with no useful media.

Use gh pr create or gh pr edit with --body-file. In T3 Code use its pull request tools in place of gh where it provides them, and link the pull request to the thread. Preserve owner edits. Preserve a leading `> **Confidence:` block, which the manager owns. Keep the body near 150 words where practical. Use one short line per criterion and link media beside the outcome. Keep the full review reports local. Show each axis separately and include findings, fixes and meaningful deferrals. Update after repairs. Example structure:

    Closes #<number>

    ## Acceptance
    - AC1 — <observable outcome> · [Screenshot](<link>)
    - AC2 — <observable outcome> · [Video](<link>)

    ## Verification
    <checks and applicable acceptance outcomes> · <tested SHA>

    ## Review
    - Standards — <count and finding → fix, or clear>
    - Spec — <count and finding → fix, or clear>
    - Deferred — <item and reason, including any unfixed over-splitting finding, or none>

Keep automated authorship markers and session links out of commits and PR descriptions. Watch checks with gh pr checks --watch after confirming workflows have registered for the pushed SHA. Distinguish no configured workflows from queued or missing required runs.
