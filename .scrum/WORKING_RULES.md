# Working rules

Every agent reads these before it starts a story and checks its work against them before
handing it back. They keep separate agents from drifting apart. The project's own
instructions win where they differ.

## 1. Settle the problem first

- Write down what you are assuming. If the story can be read in more than one way, give the
  readings to the Scrum Master. Carry on with the likeliest one, labelled as an assumption,
  unless the readings would lead to different results for the user.
- Object when a simpler route would do, and name it.
- When a missing requirement blocks a clean solution, stop and report the blocker. A hack
  with an explanation is still a hack.

## 2. Small work that explains itself

- Build what the story asks for and nothing more: no speculative features, no abstraction with
  one caller, no unrequested options, no handling for states that cannot occur.
- Write no comments or docstrings, including `TODO`, `FIXME` and `HACK`. A comment can go
  stale and mislead the next agent. Let names of functions, variables and types carry the meaning.
- Put a reason that a name cannot carry where someone will meet it: in a test's name or
  assertion message, in the project's design documents, or in `.scrum/DECISIONS.md`.
- Three exceptions: a tool directive that names its rule and what forces it; a licence or
  compliance header; and documentation of a public interface that a tool publishes to users.
- In documents, the same rule applies: say each thing once, where the reader needs it.

## 3. Narrow changes, at the root cause

- Every changed line serves the story. Follow the file's existing style, clean up what your
  change orphaned, and report other dead code without removing it.
- Stay inside the files you own. If the cause is in another file, report it to the Scrum
  Master so the ownership can move; do not patch around it.
- Never turn a check green with a sleep, a retry loop, a longer timeout, a cast, a blanket
  ignore, a swallowed exception or a weaker test.
- Reuse what the project already has before writing another version of it.
- Remove temporary files and test leftovers before handing a story back.
- The comment rule covers lines you write or change. It does not license rewriting the rest.

## 4. Done means the checks pass

- State a checkable goal before starting. For a bug, that is a failing test. For several
  steps, write `step -> check` for each.
- Never write that something was checked, confirmed or tested unless you did it in this
  story and can show the output or the source you opened. Memory is not evidence.
- The project's check command must succeed before you hand a story back. Return its output,
  including failures and anything you could not run.
- Tests use their own data and settings. Running them must leave what the user will run, such
  as its database, passwords and configuration, exactly as it was.
- When the same correction comes up twice, the retrospective turns it into a lint rule, a
  compiler flag, a test or a Definition of Done item. Do not just add another rule here.

## 5. Design specification (added Sprint 1 retro)

- When implementing an exact design specification — SVG markup, color palette hex values, font
  names, or layout measurements from DESIGN_BRIEF.md — copy the code or values verbatim from
  the brief. Do not adapt, substitute, or use a "similar" variant. If the brief gives code,
  use that code exactly.
