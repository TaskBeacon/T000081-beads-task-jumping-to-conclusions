# Task Plot Review

## Review Outcome

- Final artifact: `task_flow.png`
- Raw timeline: `references/task_plot_timeline_raw.png`
- Representative rows: easy `85:15` and difficult `60:40`
- Review rounds: five targeted ImageGen iterations plus watermark/header recomposition
- Final status: accepted for the task README

## Round Log

1. Initial generation: layout, phases, keys, and timings were correct; rejected because the candidate jars contained 25 icons.
2. Geometry correction: rejected because the jars contained only 16 icons.
3. Five-by-four correction: accepted the 20-icon geometry; requested tighter reciprocal color balancing.
4. Matrix recolor: rejected because the recolor disturbed the difficult-ratio row.
5. Single-cell recolor from the stable 20-icon version: retained as the closest stable rendering.

## Final Visual Checks

- No screen, label, arrow, or header overlap remains.
- Two equal-size candidate jars are shown in each row.
- Each candidate jar uses a clearly countable `5 x 4` bead grid.
- The row labels explicitly preserve the canonical `85:15` and `60:40` ratios.
- Orange/blue majority direction is reciprocal within each row; no hidden-source cue is shown.
- Evidence sampling is cumulative and shows the exact `SPACE`, `F`, and `J` response mapping.
- Confidence shows the ordered `50%`-`100%` choices and keys `1-6`.
- Timings match the canonical task: `2.5 s`, self-paced evidence with a technical ceiling, `30 s max`, and `0.5 s`.
- No correctness feedback, rewards, people, apparatus, invented phases, or extra task conditions appear.
- The TaskBeacon header is compact and separated from the first timeline row.

## Canonical Accuracy Note

The labels and task timing in the plot are explanatory. Exact bead identities and
all scored ratios remain defined by `config/config.yaml`, which is the canonical
source used by both the Python and web implementations.
