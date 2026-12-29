# Roles

`brief` copies the chosen parts into the builder's and the reviewer's brief, and into the Sprint check.

## Design
Decide the main task of each screen, and make it the first thing a person sees. Give it a look that
belongs to this subject, not a default template. Show empty, error and success states. Text contrast is
at least 4.5 to 1, targets are at least 44 pixels high, and everything works by keyboard with a label.

## Security
List what a stranger could read, change or block. Check permission on the server for every request.
Keep secrets out of the code. Nothing a person types may run as code, markup or a query.

## AI
Keep a small set of real examples with the answers expected, and measure against it before and after each
change. Treat model output as untrusted input. Say what happens when the model fails, is slow or is wrong.

## Operations
Make the start, stop, backup and restore steps exact, and try each one. Changing the stored format must
keep the data that is already there. Say how a person notices that it has stopped working.

## Domain
Open every source you rely on in this session and link it beside the claim it supports. Write "not
confirmed" where you could not. Mark what a qualified person has to decide.

## Legal
Name the jurisdiction, the facts and the version of each rule. Open the official text; an article
about it is "commentary only". Give risks and options, not a sign-off. A lawyer decides.

## Privacy
List which personal data is collected, why, where it goes, who sees it and when it is deleted. Collect less
where possible. Name the law that applies and what is unknown. A qualified person decides.
