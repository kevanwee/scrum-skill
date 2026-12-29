# Sources and provenance

This repository contains original workflow instructions, templates and helper code.
It does not bundle source PDFs or restricted educational slides. Text adapted from superpowers is listed below.
Ideas and framework terminology are credited below; MIT covers this repository's
original material, not the referenced works or their trademarks/licenses.

- Jesse Vincent, superpowers 7.1.0 (commit `522986d`), MIT licence: https://github.com/obra/superpowers .
  Version 0.9.0 follows its way of working: one builder and one reviewer for each piece of work, instructions
  and changes handed over as files, tests that fail first, reviews of a repair that look only at the repair, a limit on
  repairs, a named model for each role, and failures the request does not mention tied to a test. The build,
  review and repair briefs in `skills/scrum-skill/assets/briefs/` adapt its prompts in shorter words, and
  `scrum.py` prepares a change for review the way its `review-package` script does. No file was copied. Its copyright and licence notice
  is in `skills/scrum-skill/LICENSE-superpowers.txt`.
- Ken Schwaber and Jeff Sutherland, Scrum Guide (November2020), normative Scrum
  reference: https://scrumguides.org/download.html . The source Guide is CC BY-SA4.0;
  no Guide text or PDF is redistributed here.
- Pete Deemer, Gabrielle Benefield, Craig Larman and Bas Vodde, Scrum Primer2.0
  (2012), supporting practices: https://scrumprimer.org/ . Older terminology yields
  to the 2020 Guide.
- Supplied educational notes on user stories, test cases/architecture, design/Git,
  automated testing/CI and testing/CD informed general refinement and evidence
  practices. Originals/extracts are not public repository assets.
- Official skill discovery/invocation:
  https://learn.chatgpt.com/docs/build-skills .
- OpenAI plugin/package/catalog conventions:
  https://developers.openai.com/plugins/build/plugins .
- Claude Code plugin/marketplace/invocation conventions:
  https://code.claude.com/docs/en/plugins-reference and
  https://code.claude.com/docs/en/plugin-marketplaces .

Packaging references checked13 October2026. Host capabilities evolve; review current
host docs if a command or UI differs. A public repository/catalog is not an official
OpenAI/Anthropic marketplace listing, affiliation or Scrum certification.
