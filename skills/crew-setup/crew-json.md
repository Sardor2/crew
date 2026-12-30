# docs/agents/crew.json

Read by `crew` from the checkout it runs in. Every key is optional. An unknown key is an error.

| Key | Default | Meaning |
| --- | --- | --- |
| `worker_prefix` | `<main checkout folder>-ticket-` | A worker for ticket 7 is named `<prefix>7`: the Herdr terminal name and the T3 thread title. Herdr names are shared by every repo on the machine, so keep the project in it. |
| `branch_prefix` | `ticket/` | A ticket's branch starts with `<prefix><number>-`. It must match the branch `$deliver-with-verify` creates, so state a different one in delivery.md too. |
| `max_workers` | `3` | `crew spawn` refuses a worker beyond this many. |
| `worker_command` | `["claude"]` | The program a Herdr worker runs. `--model` and `--effort` from `crew spawn` are appended, then the task. |
| `workflow_paths` | `[]` | Regular expressions for files that change how every later pull request is verified, beyond the built-in ones: `.github/`, `scripts/`, `.agents/`, `.claude/`, `.codex/`, `docs/agents/`, `CODING_STANDARDS.md` and every `AGENTS.md` and `CLAUDE.md`. Add build and lint configuration here. |
| `required_checks` | `[]` | Check names the worker must report as passed in its facts file before a pull request can be graded. Use them when CI does not run a check. Spell them as delivery.md does. |
| `caps` | `{}` | Risk flags that hold a grade at Medium until the manager has judged them. |

A cap is one of:

- A regular expression, matched against each changed path without regard to case. The cap lists the paths that match.

      "auth_paths": "(session|password|sign-?in|log-?in|authenticat|csrf|cookie)"

- An object for a cap that depends on what a file says. `path` selects files. `content` is matched in each selected file on the pull request's head, without regard to case. The optional `ignore` is removed from the text first. The cap lists each file with the words found.

      "migrations_with_destructive_keywords": {
        "path": "^apps/api/database/migrations/",
        "content": "\\b(DROP|DELETE|UPDATE|TRUNCATE|RENAME|ALTER\\s+COLUMN|SET\\s+NOT\\s+NULL)\\b"
      }

  For Alembic, skip the downgrade with `"ignore": "^def downgrade\\b.*?(?=^\\S|\\Z)"`.

Name a cap for the risk, since the name is all the manager sees beside the paths. State in delivery.md's Caps section when a match is a real cap and when it is not.
