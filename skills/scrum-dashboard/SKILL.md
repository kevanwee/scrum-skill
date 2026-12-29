---
name: scrum-dashboard
description: Use when the user wants to see Sprint progress, a burndown chart, velocity or their Scrum records on one page. Makes one offline HTML page from a project's .scrum records, or from a labelled synthetic demo.
---

# Scrum dashboard

Make a page for looking at records that already exist. It is not a second set of records and promises nothing about
delivery.

For a project made with `scrum-skill`, this writes `.scrum/dashboard/index.html`. It needs Python 3.10 and nothing else:

```sh
python3 <this skill's folder>/scripts/generate_dashboard.py --records .scrum
```

`scrum-skill` runs it when a Sprint opens and closes. Run it again to refresh; it replaces only a page it made. For charts
from another source, map the data with [the schema](references/schema.md) and choose a new file name each time:

```sh
python3 <this skill's folder>/scripts/generate_dashboard.py --input data.json --output project.html
python3 <this skill's folder>/scripts/generate_dashboard.py --demo --output demo.html
```

- Missing estimates, dates and history stay missing. Never fill them in to complete a chart.
- Velocity counts only finished stories of closed Sprints. Later changes to a card do not change closed Sprints.
- The page contains every record it shows, so sharing the file shares them. Do not publish it without permission.
- Give the user the file's path, and say what is missing from it.
