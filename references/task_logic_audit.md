# Task Logic Audit

## 1. Paradigm Intent

- Task: Beads Task / Jumping-to-Conclusions
- Primary construct: sequential evidence sampling, probabilistic inference, and belief updating.
- Manipulated factors: evidence diagnosticity (`85:15` easy versus `60:40` difficult) and hidden source jar (left versus right).
- Dependent measures: draws to decision (DTD), extreme-JTC status (`DTD <= 2`), jar-choice accuracy, decision time, final confidence, and objective posterior probability at stopping.
- Key citations: Van Dael et al. (`W2112455700`), Langdon et al. (`W2114083548`), Ross et al. (`W2149279583`), Dudley et al. (`W2163505421`), and O'Reilly et al. (`W2163456594`).

## 2. Block/Trial Workflow

### Block Structure

- Total blocks: one scored block.
- Trials per block: four.
- Randomization/counterbalancing: deterministic sequential order `easy_left`, `easy_right`, `hard_left`, `hard_right`; source jar is balanced within each ratio.
- Condition weight policy: no weights are required because every label appears exactly once.
- Condition generation method: built-in `BlockUnit.generate_conditions(...)` with `order="sequential"`.
- Generated condition data shape: one scalar condition label is passed to `run_trial.py`.
- Runtime-generated trial values: none of the core experimental factors are generated at runtime. Each condition maps to a fixed 20-bead color sequence in config. Runtime code reveals that fixed sequence one item at a time.

### Trial State Machine

1. `ratio_preview`
   - Onset trigger: ratio-specific preview trigger.
   - Stimuli shown: two outlined candidate jars with 20 miniature beads per jar, exactly preserving the 85:15 or 60:40 proportion; labels identify left/right candidate composition.
   - Valid keys: none.
   - Timeout behavior: proceeds after 2.5 seconds.
   - Next state: `evidence_01`.
2. `evidence_N`
   - Onset trigger: ratio-specific evidence trigger.
   - Stimuli shown: every bead observed so far in a two-row history, plus a draw counter and a neutral draw-or-decide prompt.
   - Valid keys: SPACE requests another bead; F selects the left jar; J selects the right jar. At draw 20, only F/J remain valid.
   - Timeout behavior: after 60 seconds the task records a technical timeout and advances to the next trial without a forced scientific decision.
   - Next state: SPACE advances to `evidence_N+1`; F/J advances to `confidence`; timeout advances to `iti`.
3. `confidence`
   - Onset trigger: confidence trigger.
   - Stimuli shown: six ordered confidence options (50%, 60%, 70%, 80%, 90%, 100%).
   - Valid keys: 1-6.
   - Timeout behavior: after 30 seconds confidence is missing.
   - Next state: `iti`.
4. `iti`
   - Onset trigger: ITI trigger.
   - Stimuli shown: neutral blank screen.
   - Valid keys: none.
   - Timeout behavior: proceeds after 0.5 seconds.
   - Next state: next trial or task completion.

## 3. Condition Semantics

- Condition ID: `easy_left`
  - Participant-facing meaning: easy-ratio trial whose hidden source is the orange-majority left jar.
  - Concrete stimulus realization: candidate jars are 85 orange/15 blue versus 15 orange/85 blue; evidence contains mostly orange beads.
  - Outcome rules: F is correct.
- Condition ID: `easy_right`
  - Participant-facing meaning: easy-ratio trial whose hidden source is the blue-majority right jar.
  - Concrete stimulus realization: the same candidate jars; evidence contains mostly blue beads.
  - Outcome rules: J is correct.
- Condition ID: `hard_left`
  - Participant-facing meaning: difficult-ratio trial whose hidden source is the orange-majority left jar.
  - Concrete stimulus realization: candidate jars are 60 orange/40 blue versus 40 orange/60 blue; evidence weakly favors orange.
  - Outcome rules: F is correct.
- Condition ID: `hard_right`
  - Participant-facing meaning: difficult-ratio trial whose hidden source is the blue-majority right jar.
  - Concrete stimulus realization: the same candidate jars; evidence weakly favors blue.
  - Outcome rules: J is correct.

Participant-facing wording and static stimuli are defined in `config/*.yaml`. `src/run_trial.py` retrieves or formats those templates, while `src/utils.py` only constructs the cited bead geometry and decodes fixed config conditions. Localization therefore requires config changes rather than trial-code edits.

## 4. Response and Scoring Rules

- Response mapping: F = left jar, J = right jar, SPACE = another bead; 1-6 = 50%-100% confidence.
- Response key source: `task.key_list`, instruction text, and response templates in config.
- Missing-response policy: a per-screen technical timeout is logged; no jar choice or confidence is imputed.
- Correctness logic: the selected jar key is compared with the source key encoded by the condition.
- Reward/penalty updates: none.
- Running metrics: DTD, extreme-JTC boolean, choice correctness, decision RT, confidence, observed color counts, and equal-prior Bayesian posterior for the selected/source jar.

## 5. Stimulus Layout Plan

- Screen name: `ratio_preview`
  - Stimulus IDs shown together: two `jar_outline` rectangles, 40 miniature `bead` circles, two `ratio_label` texts, and one `preview_heading`.
  - Layout anchors: jar centers at `x=-4.8` and `x=+4.8`, heading at `y=4.8`, ratio labels at `y=-3.35`.
  - Size/spacing: each jar is `5.0 x 6.0` degrees; bead grid is 5 columns x 4 rows with 0.75-degree horizontal and 0.9-degree vertical spacing and 0.25-degree radius.
  - Readability/overlap checks: labels remain below jar bounds; heading is above both jars; the 1280x800 QA window is the audit reference.
  - Rationale: candidates are perceptually grouped and equally sized, with no cue to the hidden source.
- Screen name: `evidence_N`
  - Stimulus IDs shown together: up to 20 `bead` circles, `draw_counter`, and `evidence_prompt`.
  - Layout anchors: bead history centered from `y=0.65` to `y=1.95`; counter at `y=4.4`; prompt at `y=-3.4`.
  - Size/spacing: 10 columns x 2 rows, 1.05-degree horizontal and 1.3-degree vertical spacing, 0.38-degree radius.
  - Readability/overlap checks: history and text occupy separate vertical bands; prompt wrap width is 24 degrees.
  - Rationale: all evidence remains visible without exposing internal condition labels.
- Screen name: `confidence`
  - Stimulus IDs shown together: one multiline `confidence_prompt`.
  - Layout anchors: centered at `[0, 0]`.
  - Size/spacing: 0.64-degree text, 25-degree wrap width.
  - Readability/overlap checks: options are arranged on two rows below the question.
  - Rationale: monotonic key-to-confidence mapping is visually explicit.

## 6. Trigger Plan

- `experiment_start` / `experiment_end`: task boundaries.
- `block_start` / `block_end`: scored block boundaries.
- `preview_easy` / `preview_hard`: candidate-jar ratio preview.
- `evidence_easy` / `evidence_hard`: each new bead display.
- `draw_more`: SPACE request for additional evidence.
- `choose_left` / `choose_right`: terminal jar choice.
- `decision_timeout`: no response within the technical window.
- `confidence`: confidence screen onset.
- `confidence_1` through `confidence_6`: confidence response.
- `confidence_timeout`: missing confidence rating.
- `iti`: neutral inter-trial interval.

## 7. Architecture Decisions (Auditability)

- `main.py` runtime flow style: one direct mode-aware flow with instruction, one built-in condition block, completion screen, and CSV save.
- `utils.py` used: yes.
- Exact purpose: immutable condition decoding, cited fixed evidence sequences, participant-visible bead/jar geometry, and a pure Bayesian posterior calculation.
- Custom controller used: no.
- Custom condition generator used: no; scalar labels fully represent ratio and source-jar factors.
- Legacy/backward-compatibility fallback logic required: no.
- Infrastructure ownership: PsyFlow owns trial identity, condition scheduling, response capture, timing scaling, triggers, context, and persistence.

## 8. Inference Log

- Decision: four scored trials, crossing two ratios with two source jars.
  - Why inference was required: studies vary from one condition to multiple repeated trials.
  - Citation-supported rationale: the selected literature consistently treats ratio and source as the defining factors; the minimal balanced crossing preserves both.
- Decision: F/J/SPACE keyboard mapping.
  - Why inference was required: published computerized versions use varying keys and buttons.
  - Citation-supported rationale: all versions require a left/right jar choice and an explicit request for more evidence.
- Decision: 60-second decision and 30-second confidence technical ceilings.
  - Why inference was required: the behavioral protocol is self-paced.
  - Citation-supported rationale: generous ceilings preserve self-paced behavior while guaranteeing runtime completion.
- Decision: 2.5-second ratio preview and 0.5-second ITI.
  - Why inference was required: timing is not standardized across the classic studies.
  - Citation-supported rationale: the preview is long enough to inspect both proportions, and the neutral ITI adds no evidence or feedback.
- Decision: fixed easy and difficult sequences with contradictory observations and exact 20-item limits.
  - Why inference was required: exact published sequences differ across implementations.
  - Citation-supported rationale: the canonical protocol uses predetermined sequences so all participants receive identical evidence.

## Contract Note

Participant-facing labels, instructions, options, and fixed evidence sequences are config-defined. Trial code contains no participant-facing wording and does not generate experimental factors.

## Data and timing notes · 2026-12-13

A decision is required to define `draws_to_decision`. Use `draws_observed` for the evidence count on every trial, including technical timeouts. Earlier versions populated both quantities under the decision field. Exclude timeout rows before combining old and new data. An unanswered choice skips confidence, while an unanswered rating preserves the choice. The last draw offers only jar selection. The reported mean is N/A if nobody decided on any trial. The fixed left/right sequence within each ratio remains predictable across repeated sessions.
