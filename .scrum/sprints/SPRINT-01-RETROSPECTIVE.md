# Sprint 1 Retrospective

Run by: agents
Date: 2026-12-26

## What went well

- All 16 Sprint 1 points delivered in one sprint with no returned stories.
- Sequential checking caught the `confirm()` dialog problem before the sprint closed.
- The plan check correctly caught two design problems (reach limited to same building; no tools to add after Sprint 1) that would have made the result useless.
- The browser-based second check for US-1.4 confirmed responsive layout at 320px; the first check correctly escalated rather than passing without evidence.

## What did not go well

1. **`confirm()` dialog used in manage page remove**, even though the plan check and US-3's criteria explicitly established that `confirm()` dialogs are suppressed on mobile and must not be used. The engineer applied the rule to returns (US-3) but not to removes (US-5), and the US-5 checker noted it as a usability risk but did not fail the story on it because US-5's criteria did not explicitly prohibit it.

## Changes applied now

**Definition of Done — added one line:**
> All destructive actions (remove, delete) must use an inline page confirmation section, not a browser `confirm()` dialog.

This makes the standard explicit and enforceable in every future story check, not just US-3.

The `confirm()` bug in the existing remove button is tracked as US-6 and will be fixed in Sprint 2.

## Changes not made

No other process changes are needed. The checker correctly escalated the browser-only test; the sequential check approach is sound for this environment.
