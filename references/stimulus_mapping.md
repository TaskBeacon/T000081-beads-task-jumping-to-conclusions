# Stimulus Mapping

## Mapping Table

| Condition | Stage/Phase | Stimulus IDs | Participant-Facing Content | Source Paper ID | Evidence (quote/figure/table) | Implementation Mode | Asset References | Notes |
|---|---|---|---|---|---|---|---|---|
| `easy_left` | `ratio_preview, evidence` | `jar_outline, bead, ratio_label, evidence_prompt, draw_counter` | Two candidate jars show complementary 85:15 orange/blue compositions; the cumulative sequence is sampled from the orange-majority left jar. | `W2112455700`, `W2114083548`, `W2149279583` | Methods describe two complementary 85:15 jars, a hidden source, and sequential bead evidence. | `psychopy_builtin` | `n/a` | The hidden source is never disclosed before choice. |
| `easy_right` | `ratio_preview, evidence` | `jar_outline, bead, ratio_label, evidence_prompt, draw_counter` | The same complementary 85:15 candidates are shown; the cumulative sequence is sampled from the blue-majority right jar. | `W2112455700`, `W2114083548`, `W2149279583` | Methods describe the same easy ratio with either candidate jar as the source. | `psychopy_builtin` | `n/a` | Sequence colors are the inverse of the left-source version. |
| `hard_left` | `ratio_preview, evidence` | `jar_outline, bead, ratio_label, evidence_prompt, draw_counter` | Two candidate jars show complementary 60:40 orange/blue compositions; the cumulative sequence is sampled from the orange-majority left jar. | `W2112455700`, `W2163505421`, `W2149279583` | Methods/review describe the more ambiguous 60:40 version and DTD choice process. | `psychopy_builtin` | `n/a` | The difficult sequence contains more contradictory evidence. |
| `hard_right` | `ratio_preview, evidence` | `jar_outline, bead, ratio_label, evidence_prompt, draw_counter` | The same complementary 60:40 candidates are shown; the cumulative sequence is sampled from the blue-majority right jar. | `W2112455700`, `W2163505421`, `W2149279583` | Methods/review describe the more ambiguous 60:40 version and DTD choice process. | `psychopy_builtin` | `n/a` | Sequence colors are the inverse of the left-source version. |
| `all conditions` | `instruction` | `instruction` | Chinese instructions explain the two hidden-source jars, with-replacement sampling, and the F/J/SPACE mapping. | `W2149279583` | Canonical descriptions explicitly teach jar proportions and the draw-or-decide rule. | `psychopy_builtin` | `n/a` | Participant-facing Chinese text uses SimHei. |
| `all conditions` | `confidence` | `confidence_prompt` | A six-level 50%-100% confidence scale appears after the jar decision. | `W2114083548` | The decide version uses a six-point scale from 50-50 uncertainty to complete certainty. | `psychopy_builtin` | `n/a` | Numeric keys 1-6 select the ordered scale. |
| `all conditions` | `iti` | `blank` | A neutral blank screen separates trials and provides no correctness feedback. | `W2149279583` | The DTD task measures evidence stopping without requiring reinforcement feedback. | `psychopy_builtin` | `n/a` | Prevents feedback-driven learning across the four trials. |

Allowed implementation modes:

- `psychopy_builtin`
- `generated_reference_asset`
- `licensed_external_asset`
