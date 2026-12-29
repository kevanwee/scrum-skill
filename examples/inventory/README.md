# Example: the records of a new project

An invented project. This shows what the script makes, not a finished Sprint.

```sh
python3 skills/scrum-skill/scripts/scrum.py --root /path/to/empty-project start --name "Inventory" <<'REQUEST'
Staff can inspect stock changes.
REQUEST
```

It makes these files, and a Git repository if there was none:

```text
.gitignore
.scrum/DEFINITION_OF_DONE.md
.scrum/PRODUCT_BACKLOG.md
.scrum/PRODUCT_GOAL.md
.scrum/browse.py
.scrum/metrics.json
```

Then it says what to do next. Running it again changes nothing and shows where the project stands.
