---
name: coding-standards
description: Shared coding rules with stable IDs for names, errors, comments, tests and when to split code. Read before writing or reviewing code in a project whose CODING_STANDARDS.md or delivery.md points here.
---

# Coding standards

Rules that hold in every project and language. A project's own `CODING_STANDARDS.md` adds its repository map, its stack rules and any exception to a rule here, and wins where the two differ. Formatting, types and imports belong to tooling and are not repeated here.

A review cites the rule ID, the affected code and a concrete cost.

## Names

**N1. Use the project's glossary word everywhere.** Code, tests, UI text, tickets and commits use one word per thing, in English. Record a newly agreed term in the glossary in the same change. A synonym hides code from the next search.

**N2. Make intent and units visible.** Name a thing for what it holds or does: `canReassign`, `issueOffer`, `durationMs`, `amountUzs`, not `flag`, `process`, `duration`, `value`, `data`. A boolean reads as a yes or no answer. Put the unit in the name when the type does not carry it.

**N3. Say whether a function reads or writes.** Readers use `find` (may return nothing), `get`, `list` or `count`. Writers name the change: `create`, `disable`, `record`. `process` and `handle` say neither.

**N4. One thing keeps one name across layers.** The column, the API field and the client field share a name, so one search follows a value from the database to the screen.

## Errors

**E1. Validate outside data once, at entry.** Narrow unknown values at every boundary: HTTP, jobs, configuration, files, other services, native code. Inside, trust the types. A cast or type assertion validates nothing. Check mutable facts, such as authority or a record's revision, at the operation that depends on them.

**E2. Expected failures are codes, translated once.** Domain code exposes meaningful failures. The boundary maps each to a stable code with safe parameters. The surface the person sees turns the code into words. One code can be shown in every language and checked exactly in a test.

**E3. Keep sensitive data out of diagnostics.** Log a named event with safe fields and opaque ids. Credentials, tokens, personal details and raw requests stay out of logs, job payloads, traces and evidence. Fixtures and screenshots use fictional data.

**E4. Catch only the error you can handle, where you can handle it.** Catch to recover, clean up or translate, and keep the cause. An error nobody can handle should fail loudly. A swallowed error turns a loud bug into quiet wrong data.

## Comments

**C1. Write code without comments. Add one only for a why the code cannot show.** A constraint, a trap or a surprising order earns one or two lines. What the code does belongs to the code, history to the commit message, how a feature works to the spec, longer reasoning to an ADR.

```ts
// Two edits that swap numbers would each wait for the other's index entry and deadlock.
```

## When to split code

The most common defect in agent-written code is code split into too many small pieces. Aim for code a new developer understands by reading top to bottom in one place. The rules aim at the right amount of abstraction, not the least: R7 pulls the other way on purpose.

- **Deletion test.** Imagine inlining the piece. If complexity comes back in several places, it earns its place. If it just disappears, it was only a jump for the reader.
- **Deep modules.** A good piece has a small interface that hides a lot of work. A shallow piece has an interface about as big as its body.

**R1. Give a single-caller piece real logic to hide.** A function, hook, class or component with one caller needs about five non-trivial lines, its own test or a glossary name. Steps that run once, in order, stay in order in one body. If the best name is vague or longer than the body, inline it.

```py
# bad: the reader jumps three times to learn a six-line flow
def register(form):
    account = _build_account(form)
    _save(account)
    _notify(account)

# good: one flow, top to bottom
def register(form):
    account = Account(email=form.email, name=form.name)
    session.add(account)
    mailer.send_welcome(account.email)
```

**R2. No pass-through.** Remove a function, method, hook or class that only calls another with the same or renamed arguments. A layer must give a different abstraction.

```ts
// Not a pass-through: it supplies two of the three arguments for both of its callers.
const claimNumber = (write: Promise<unknown>) =>
  claimUnique("orders_number", "ORDER_NUMBER_TAKEN", write)
```

**R3. Read a value where it is used.** Do not pass it through three or more levels that only hand it on. Use the framework's context or dependency mechanism, or move the code closer to the value.

**R4. No abstraction for later.** Write no interface, protocol, factory or strategy with one implementation, and no option, type parameter, plugin point or empty file without a second use today. A fake in a test is not a second implementation, unless the seam is the point of the change.

**R5. Keep together what is understood together.** No split that must be read on both sides to be understood: shared hidden state, a fixed call order, a second function that only makes sense after the first.

**R6. Undo the wrong abstraction.** A shared helper that grew a flag, a mode or an `if` for one caller is the wrong one. Inline it into its callers, then extract only what is really shared.

**R7. Wait for three real copies before removing duplication.** Two are enough when the logic is risky, such as money or dates, so a risky rule lives in one place. The copies must change for the same reason. Three near-copies of non-trivial logic added in one change is a finding too.

**R8. Justify a new file.** It is either one of the files the project's guide names for a feature, or it has a second importer. Until then a helper stays beside its caller. Name the file for what it holds, not `utils`, `helpers` or `misc`.

**R9. Explain surprising constraints.** State the reason for one beside the code, especially for concurrency and recovery (C1).

### When splitting is right

Keep a split when at least one of S1–S8 is true. Such a match outranks R1–R8. A reviewer asks the author which one.

- **S1.** It hides real complexity behind a simpler interface: money, dates and time zones, state machines, retries, parsing.
- **S2.** Three callers use it now (two for risky logic) and change for the same reason.
- **S3.** It is a pure function worth testing alone.
- **S4.** It is a real seam: two adapters exist, or it is the edge to an outside system.
- **S5.** It wraps an effect that syncs with an outside system and has a concrete name.
- **S6.** Two unrelated jobs shared one body by accident.
- **S7.** Its name saves the reader from a hard body, not from two or three obvious lines.
- **S8.** A written rule asks for it.

**S9. Know when to split a UI component.** Split it when it has its own state, is reused, or its parent no longer fits on a screen. The result must still pass R1–R8.

Signs a split is wrong: a vague name, one caller, a flag argument, a signature as long as the body.

## Tests

**T1. Test one observable behavior at a time, test-first.** Use the ticket's approved interfaces. See the test fail for the intended reason, make the smallest passing change, then continue. Name the test for the behavior in plain words, so a list of failures reads as a list of broken rules. Use independent expected values.

**T2. Exercise real boundaries and fake only the edges.** Test through the public interface a consumer uses. Use the real database for queries, transactions and concurrent writes. Replace only what lies outside the system: other services, the network, the clock. Move the clock instead of sleeping. A mock of our own code tests the mock.

**T3. Each test builds the few records it needs.** The reader sees in the test what matters for it, and a change to seed data cannot break it. Exact edge values live in the test that checks them.

**T4. One home per rule.** Test a rule's every edge once, in the part that owns it. The layers above test their own job: mapping, access, what is shown and sent. The same rule tested at three layers is three tests to change and still one proof.

**T5. Compare the whole answer when it is small.** Checking one field misses a field that leaked and a field that went missing.
