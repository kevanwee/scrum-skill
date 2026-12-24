# Contributing

Start with a [good first issue](https://github.com/kevanwee/scrum-skill/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)
or propose an invented, reproducible workflow improvement. Useful contributions include
host-specific setup evidence, non-software examples, accessible docs and routing edge cases.
Discuss larger changes in an issue first; keep PRs focused and state what was actually tested.

Propose small behavior-backed changes. Keep one canonical skill and compatible host
manifests. Test with invented inputs in an isolated workspace; never upload project
plans, original reference PDFs or actual stakeholder data as a reproduction.

Run:

```text
python scripts/validate_package.py
python -m unittest discover -s tests -v
```

The README diagrams come from `docs/diagrams/*.json`. After a change, run archify's
`finalize architecture` on the file, export the light and dark SVGs, then add the moving dot to each
with `python docs/diagrams/animate.py <exported.svg> assets/<name>.svg` (`<name>-dark.svg` for the dark
one) and look at them. The README shows the one that matches the reader's theme. The order of the
steps is in that script. The dot is off for readers who ask for reduced motion. A metadata validator
cannot prove runtime invocation or Scrum facilitation behavior. State evaluation scope.

The website is plain HTML, CSS and JavaScript in `site/`. The diagrams and the example records
page are added when it is published, so preview it like this and open
http://localhost:8000/scrum-skill/:

```text
python scripts/publish_site.py _site/scrum-skill
python -m http.server --directory _site
```

Look at it at phone and desktop width, in light and dark, before you open a pull request. When
`EVALUATION.md` changes, update the testing section of the page as well.

Scrum Master or QA reviews/merges after required checks. Human/project acceptance and
production release remain separate. Update version for published behavior/packaging
changes, and add a sanitized regression for a demonstrated failure. Never auto-sync a
consumer project's private instructions or overwrite its configured quality criteria.
