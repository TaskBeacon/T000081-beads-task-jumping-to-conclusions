from __future__ import annotations

from typing import Any

from psyflow import StimUnit, next_trial_id, set_trial_context

from .utils import (
    TrialPlan,
    make_evidence_display,
    make_jar_preview,
    objective_posterior_left,
    resolve_condition,
)


def _context(
    unit: StimUnit,
    *,
    trial_id: int,
    block_id: str,
    plan: TrialPlan,
    phase: str,
    deadline: float,
    keys: list[str],
    stim_id: str,
    extras: dict[str, Any] | None = None,
) -> None:
    factors = {**plan.to_dict(), "stage": phase, **(extras or {})}
    set_trial_context(
        unit,
        trial_id=trial_id,
        phase=phase,
        deadline_s=deadline,
        valid_keys=keys,
        block_id=block_id,
        condition_id=plan.condition_id,
        task_factors=factors,
        stim_id=stim_id,
    )


def run_trial(
    win,
    kb,
    settings,
    condition,
    stim_bank,
    trigger_runtime,
    block_id=None,
    block_idx=None,
):
    plan = resolve_condition(str(condition), settings)
    trial_id = next_trial_id()
    block_name = str(block_id or "scored")
    data: dict[str, Any] = {
        "trial_id": trial_id,
        "subject_id": settings.subject_id,
        "run_mode": settings.run_mode,
        "phase": "evidence",
        "block_id": block_name,
        "block_idx": int(block_idx or 0),
        **plan.to_dict(),
    }

    preview = StimUnit(
        "ratio_preview", win, kb, runtime=trigger_runtime
    ).add_stim(*make_jar_preview(stim_bank, plan))
    _context(
        preview,
        trial_id=trial_id,
        block_id=block_name,
        plan=plan,
        phase="ratio_preview",
        deadline=float(settings.preview_duration),
        keys=[],
        stim_id=f"candidate_jars_{plan.ratio_label}",
    )
    preview.show(
        duration=float(settings.preview_duration),
        onset_trigger=settings.triggers.get(
            "preview_easy" if plan.ratio_label == "85:15" else "preview_hard"
        ),
    ).to_dict(data)

    max_draws = int(settings.max_draws)
    observed: list[str] = []
    choice_key = None
    decision_rt = None
    timed_out = False
    for draw_index, color in enumerate(plan.evidence_sequence, start=1):
        observed.append(color)
        valid_keys = ["f", "j"] if draw_index == max_draws else ["space", "f", "j"]
        evidence = StimUnit(
            f"evidence_{draw_index:02d}", win, kb, runtime=trigger_runtime
        ).add_stim(
            *make_evidence_display(stim_bank, observed, max_draws)
        )
        _context(
            evidence,
            trial_id=trial_id,
            block_id=block_name,
            plan=plan,
            phase="evidence",
            deadline=float(settings.decision_window),
            keys=valid_keys,
            stim_id=f"{plan.condition_id}_draw_{draw_index:02d}",
            extras={"draw_index": draw_index, "observed_color": color},
        )
        evidence.capture_response(
            keys=valid_keys,
            duration=float(settings.decision_window),
            onset_trigger=settings.triggers.get(
                "evidence_easy" if plan.ratio_label == "85:15" else "evidence_hard"
            ),
            response_trigger={
                "space": settings.triggers.get("draw_more"),
                "f": settings.triggers.get("choose_left"),
                "j": settings.triggers.get("choose_right"),
            },
            timeout_trigger=settings.triggers.get("decision_timeout"),
            terminate_on_response=True,
        ).to_dict(data)
        response = evidence.get_state("response", None)
        if response in {"f", "j"}:
            choice_key = str(response)
            decision_rt = evidence.get_state("rt", None)
            break
        if response is None:
            timed_out = True
            break

    draws_to_decision = len(observed)
    posterior_left = objective_posterior_left(
        observed, plan.majority_probability
    )
    posterior_source = (
        posterior_left if plan.source_side == "left" else 1.0 - posterior_left
    )
    correct = None if choice_key is None else choice_key == plan.source_key
    outcome = (
        "timeout"
        if timed_out or choice_key is None
        else "correct"
        if correct
        else "incorrect"
    )
    data.update(
        observed_sequence="|".join(observed),
        orange_draws=sum(color == "orange" for color in observed),
        blue_draws=sum(color == "blue" for color in observed),
        draws_observed=draws_to_decision,
        decision_timed_out=choice_key is None,
        draws_to_decision=draws_to_decision if choice_key else None,
        extreme_jtc=bool(
            choice_key is not None
            and draws_to_decision <= int(settings.extreme_jtc_max_draws)
        ),
        response_key=str(choice_key or ""),
        decision_rt=decision_rt,
        response_rt=decision_rt,
        correct=correct,
        outcome=outcome,
        posterior_left_at_decision=posterior_left,
        posterior_source_at_decision=posterior_source,
    )

    confidence_key = None
    if choice_key is not None:
        confidence = StimUnit(
            "confidence", win, kb, runtime=trigger_runtime
        ).add_stim(stim_bank.get("confidence_prompt"))
        confidence_keys = ["1", "2", "3", "4", "5", "6"]
        _context(
            confidence,
            trial_id=trial_id,
            block_id=block_name,
            plan=plan,
            phase="confidence",
            deadline=float(settings.confidence_window),
            keys=confidence_keys,
            stim_id="confidence_50_to_100",
            extras={"draw_index": draws_to_decision},
        )
        confidence.capture_response(
            keys=confidence_keys,
            duration=float(settings.confidence_window),
            onset_trigger=settings.triggers.get("confidence"),
            response_trigger={
                key: settings.triggers.get(f"confidence_{key}")
                for key in confidence_keys
            },
            timeout_trigger=settings.triggers.get("confidence_timeout"),
            terminate_on_response=True,
        ).to_dict(data)
        confidence_key = confidence.get_state("response", None)

    confidence_values = list(settings.confidence_values)
    confidence_pct = (
        int(confidence_values[int(confidence_key) - 1])
        if confidence_key is not None
        else None
    )
    data.update(
        confidence_key=str(confidence_key or ""),
        confidence_pct=confidence_pct,
        confidence_presented=bool(choice_key),
        confidence_timed_out=not confidence_key if choice_key else None,
    )

    iti = StimUnit("iti", win, kb, runtime=trigger_runtime).add_stim(
        stim_bank.get("blank")
    )
    _context(
        iti,
        trial_id=trial_id,
        block_id=block_name,
        plan=plan,
        phase="iti",
        deadline=float(settings.iti_duration),
        keys=[],
        stim_id="blank",
    )
    iti.show(
        duration=float(settings.iti_duration),
        onset_trigger=settings.triggers.get("iti"),
    ).to_dict(data)
    return data
