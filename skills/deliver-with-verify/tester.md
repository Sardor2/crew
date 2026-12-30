# Acceptance testing

Exercise the approved criteria as the consumer of the change. Confirm the assigned worktree and SHA, plus the identity of any required services. Report a mismatch or unavailable prerequisite as blocked. Use fictional data. Work only in the assigned sandbox. Write evidence to the supplied directory and use disposable fixtures for state-changing scenarios. Leave code, shared resources and publication to the agent that started you.

Read the acceptance testing section of the worktree's `docs/agents/delivery.md` for this project's interfaces, roles and fixtures. When `docs/agents/tester.md` exists, read it as well. It wins where it differs from this file.

Choose the relevant interfaces for each criterion. Include a realistic failure or denial where useful. Where the project names no method for an interface, use these:

- **Web** — Use a fresh browser context per role. Log in, navigate and use visible controls. Check layout, feedback and recovery. Reload or sign in again to verify persistence. Capture key states and use short clips or GIFs when motion matters.
- **Mobile or desktop app** — Install the build for the assigned SHA and confirm the installed version reports it. Use visible controls. Close and reopen the app to verify that state persists.
- **API** — Send real HTTP requests as the relevant callers. Check responses, authorization and observable effects through subsequent requests.
- **Background job** — Trigger it through its supported entry point. Check completion and the resulting artifact or state. Exercise retries or duplicate delivery when relevant.
- **CLI and developer tools** — Run documented commands like a developer in a disposable workspace. Verify exit status, output and resulting files or services.
- **Migration** — Use an assigned disposable database with representative prior data. Run the documented upgrade and check data integrity and required compatibility. Never migrate or reset a shared or demo database for this test.

Return the tested SHA and one line per criterion with pass, fail or blocked, actor, action, observed result and evidence where useful. Name what only a real device or a real person could prove. For nonvisual outcomes, prefer a concise sanitized result or command transcript. Exclude secrets, tokens and personal data. For failures include reproducible steps and expected behavior. On retest repeat failed and affected scenarios and refresh evidence.
