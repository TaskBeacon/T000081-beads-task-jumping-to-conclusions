# Parameter Mapping

## Mapping Table

| Parameter ID | Config Path | Implemented Value | Source Paper ID | Evidence (quote/figure/table) | Decision Type | Notes |
|---|---|---|---|---|---|---|
| `ratio_easy` | `task.ratio_easy` | `0.85` | `W2112455700`, `W2114083548` | Methods describe complementary 85:15 two-jar conditions. | `direct` | The left candidate jar is orange-majority and the right candidate jar is blue-majority. |
| `ratio_hard` | `task.ratio_hard` | `0.60` | `W2112455700`, `W2163505421` | Methods/review distinguish the more ambiguous complementary 60:40 condition. | `direct` | Used as the difficult condition. |
| `condition_schedule` | `task.conditions` | `easy_left, easy_right, hard_left, hard_right` | `W2112455700`, `W2149279583` | The paradigm hides one of two complementary jars and presents a predetermined sequence. | `adapted` | Four balanced trials cross ratio difficulty with hidden source jar. |
| `condition_order` | `main.py: BlockUnit.generate_conditions(order="sequential")` | Easy pair followed by hard pair | `W2112455700` | Published variants commonly administer the easy ratio before the difficult ratio. | `adapted` | Source side is counterbalanced within each ratio. |
| `draw_replacement` | `task.sampling_with_replacement` | `true` | `W2149279583` | Canonical descriptions return each observed bead before the next draw. | `direct` | Each displayed bead is conditionally independent given the hidden jar. |
| `max_draws` | `task.max_draws` | `20` | `W2114083548`, `W2112455700` | Decide-version procedures use a maximum sequence of 20 observations. | `direct` | At draw 20, only a jar choice is accepted. |
| `evidence_persistence` | `task.keep_draws_visible` | `true` | `W2149279583` | Computerized variants retain the accumulated bead history to reduce memory demand. | `adapted` | The screen uses a two-row 10-column bead history. |
| `decision_keys` | `task.key_list` | `F=left jar, J=right jar, SPACE=another bead` | `W2149279583` | After each observation, participants either request another bead or choose a jar. | `adapted` | Symmetric keyboard mapping inferred for TaskBeacon; instructions teach it once. |
| `decision_window` | `timing.decision_window` | `60 s per bead display` | `W2149279583` | Decisions are self-paced after each bead. | `inferred` | A generous ceiling prevents indefinite runtime while approximating self-paced responding. |
| `confidence_levels` | `task.confidence_values` | `50, 60, 70, 80, 90, 100%` | `W2114083548` | The decide version records confidence on a six-level scale from chance to certainty. | `direct` | Keys 1-6 map monotonically to the six values. |
| `confidence_window` | `timing.confidence_window` | `30 s` | `W2114083548` | Confidence rating is participant paced. | `inferred` | A generous technical ceiling is used. |
| `trial_feedback` | `src/run_trial.py` | No correctness feedback | `W2149279583` | The canonical DTD outcome is the stopping decision rather than trialwise reinforcement. | `adapted` | A blank inter-trial interval avoids training the response policy. |
| `iti_duration` | `timing.iti_duration` | `0.5 s` | `W2149279583` | No fixed inter-trial interval is prescribed for the self-paced behavioral version. | `inferred` | Short neutral separation between trials. |
| `extreme_jtc` | `analysis.extreme_jtc_max_draws` | `DTD <= 2` | `W2163505421` | The systematic review identifies decisions after one or two draws as extreme JTC. | `direct` | Stored as a boolean per trial. |
| `objective_posterior` | `src/utils.py: objective_posterior` | Equal-prior Bayes posterior from cumulative color counts | `W2163456594`, `W2149279583` | Surprise and cumulative evidence can be separated in model-update analyses. | `adapted` | Logged for audit and downstream belief-updating analysis; it does not control the task. |

Decision type values:

- `direct`
- `adapted`
- `inferred`
