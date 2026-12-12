from __future__ import annotations

from dataclasses import dataclass
from math import exp, log
from typing import Any, Iterable


ORANGE = "#E67E22"
BLUE = "#2E6FBA"


@dataclass(frozen=True)
class TrialPlan:
    condition_id: str
    ratio_label: str
    majority_probability: float
    source_side: str
    source_key: str
    source_color: str
    evidence_sequence: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "condition_id": self.condition_id,
            "ratio_label": self.ratio_label,
            "majority_probability": self.majority_probability,
            "source_side": self.source_side,
            "source_key": self.source_key,
            "source_color": self.source_color,
            "evidence_sequence": "|".join(self.evidence_sequence),
        }


def resolve_condition(condition: str, settings: Any) -> TrialPlan:
    condition_id = str(condition)
    try:
        ratio_name, source_side = condition_id.split("_", 1)
    except ValueError as exc:
        raise ValueError(f"Invalid beads-task condition: {condition_id}") from exc
    if ratio_name not in {"easy", "hard"} or source_side not in {"left", "right"}:
        raise ValueError(f"Invalid beads-task condition: {condition_id}")

    probability = (
        float(settings.ratio_easy)
        if ratio_name == "easy"
        else float(settings.ratio_hard)
    )
    ratio_label = f"{round(probability * 100)}:{round((1.0 - probability) * 100)}"
    sequences = dict(settings.evidence_sequences)
    sequence = tuple(str(color) for color in sequences[condition_id])
    max_draws = int(settings.max_draws)
    if len(sequence) != max_draws:
        raise ValueError(
            f"{condition_id} has {len(sequence)} beads; expected {max_draws}"
        )
    if any(color not in {"orange", "blue"} for color in sequence):
        raise ValueError(f"{condition_id} contains an unsupported bead color")

    return TrialPlan(
        condition_id=condition_id,
        ratio_label=ratio_label,
        majority_probability=probability,
        source_side=source_side,
        source_key="f" if source_side == "left" else "j",
        source_color="orange" if source_side == "left" else "blue",
        evidence_sequence=sequence,
    )


def _color_hex(color_name: str) -> str:
    return ORANGE if color_name == "orange" else BLUE


def _mixed_composition(
    majority_count: int,
    majority_color: str,
    minority_color: str,
) -> list[str]:
    total = 20
    minority_count = total - majority_count
    minority_positions = {
        int((index + 1) * (total + 1) / (minority_count + 1) + 0.5) - 1
        for index in range(minority_count)
    }
    return [
        minority_color if index in minority_positions else majority_color
        for index in range(total)
    ]


def make_jar_preview(stim_bank: Any, plan: TrialPlan) -> list[Any]:
    probability = plan.majority_probability
    majority_pct = round(probability * 100)
    minority_pct = 100 - majority_pct
    majority_count = round(probability * 20)
    stimuli = [
        stim_bank.get_and_format("preview_heading", ratio=plan.ratio_label),
        stim_bank.rebuild("jar_outline", pos=[-4.8, 0.5]),
        stim_bank.rebuild("jar_outline", pos=[4.8, 0.5]),
        stim_bank.get_and_format(
            "jar_label_left",
            majority_pct=majority_pct,
            minority_pct=minority_pct,
        ),
        stim_bank.get_and_format(
            "jar_label_right",
            majority_pct=majority_pct,
            minority_pct=minority_pct,
        ),
    ]
    jar_specs = (
        (-4.8, _mixed_composition(majority_count, "orange", "blue")),
        (4.8, _mixed_composition(majority_count, "blue", "orange")),
    )
    for center_x, colors in jar_specs:
        for index, color in enumerate(colors):
            col, row = index % 5, index // 5
            stimuli.append(
                stim_bank.rebuild(
                    "bead",
                    pos=[center_x + (col - 2) * 0.75, 2.25 - row * 0.9],
                    fillColor=_color_hex(color),
                    lineColor=_color_hex(color),
                    radius=0.25,
                )
            )
    return stimuli


def make_evidence_display(
    stim_bank: Any,
    observed_colors: Iterable[str],
    max_draws: int,
) -> list[Any]:
    colors = list(observed_colors)
    stimuli = [
        stim_bank.get_and_format(
            "draw_counter",
            draw_count=len(colors),
            max_draws=max_draws,
        ),
        stim_bank.get("final_prompt" if len(colors) == max_draws else "evidence_prompt"),
    ]
    for index, color in enumerate(colors):
        col, row = index % 10, index // 10
        stimuli.append(
            stim_bank.rebuild(
                "bead",
                pos=[(col - 4.5) * 1.05, 1.95 - row * 1.3],
                fillColor=_color_hex(color),
                lineColor=_color_hex(color),
                radius=0.38,
            )
        )
    return stimuli


def objective_posterior_left(
    observed_colors: Iterable[str],
    majority_probability: float,
) -> float:
    colors = list(observed_colors)
    orange_count = sum(color == "orange" for color in colors)
    blue_count = len(colors) - orange_count
    log_odds_left = (orange_count - blue_count) * log(
        majority_probability / (1.0 - majority_probability)
    )
    if log_odds_left >= 0:
        return 1.0 / (1.0 + exp(-log_odds_left))
    exp_value = exp(log_odds_left)
    return exp_value / (1.0 + exp_value)
