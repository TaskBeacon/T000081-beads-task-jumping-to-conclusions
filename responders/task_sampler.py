from __future__ import annotations

from psyflow.sim.contracts import Action


class ScriptedResponder:
    """Deterministic mechanism-complete responder used by scripted simulation."""

    def start_session(self, session, rng):
        pass

    def on_feedback(self, feedback):
        pass

    def end_session(self):
        pass

    def act(self, observation):
        keys = [str(key) for key in (observation.valid_keys or [])]
        factors = dict(getattr(observation, "task_factors", {}) or {})
        phase = str(factors.get("stage", getattr(observation, "phase", "")))
        if not keys:
            return Action(key=None, rt_s=None)
        if phase in {"instruction", "good_bye"}:
            return Action(key="space", rt_s=0.02)
        if phase == "confidence":
            return Action(key="5", rt_s=0.02)
        if phase == "evidence":
            draw_index = int(factors.get("draw_index", 1))
            target_draws = 3 if factors.get("ratio_label") == "85:15" else 5
            if draw_index < target_draws and "space" in keys:
                return Action(key="space", rt_s=0.02)
            return Action(key=str(factors.get("source_key", "f")), rt_s=0.02)
        return Action(key=keys[0], rt_s=0.02)


class TaskSamplerResponder:
    def __init__(
        self,
        accuracy=0.9,
        easy_mean_draws=3,
        hard_mean_draws=6,
        confidence_correct=90,
        confidence_incorrect=70,
    ):
        self.accuracy = float(accuracy)
        self.easy_mean_draws = int(easy_mean_draws)
        self.hard_mean_draws = int(hard_mean_draws)
        self.confidence_correct = int(confidence_correct)
        self.confidence_incorrect = int(confidence_incorrect)
        self.rng = None
        self.last_choice_correct = True
        self.target_draws_by_trial = {}

    def start_session(self, session, rng):
        self.rng = rng

    def on_feedback(self, feedback):
        pass

    def end_session(self):
        pass

    def act(self, observation):
        keys = [str(key) for key in (observation.valid_keys or [])]
        factors = dict(getattr(observation, "task_factors", {}) or {})
        phase = str(factors.get("stage", getattr(observation, "phase", "")))
        if not keys:
            return Action(key=None, rt_s=None)
        if phase in {"instruction", "good_bye"}:
            return Action(key="space", rt_s=0.02)
        if phase == "confidence":
            target = (
                self.confidence_correct
                if self.last_choice_correct
                else self.confidence_incorrect
            )
            confidence_values = [50, 60, 70, 80, 90, 100]
            key = str(
                min(
                    range(1, 7),
                    key=lambda index: abs(confidence_values[index - 1] - target),
                )
            )
            return Action(key=key, rt_s=0.35)
        if phase == "evidence":
            trial_id = str(getattr(observation, "trial_id", "trial"))
            draw_index = int(factors.get("draw_index", 1))
            if trial_id not in self.target_draws_by_trial:
                mean_draws = (
                    self.easy_mean_draws
                    if factors.get("ratio_label") == "85:15"
                    else self.hard_mean_draws
                )
                jitter = self.rng.choice([-1, 0, 0, 1]) if self.rng else 0
                self.target_draws_by_trial[trial_id] = max(1, mean_draws + jitter)
            if draw_index < self.target_draws_by_trial[trial_id] and "space" in keys:
                return Action(key="space", rt_s=0.45)

            source_key = str(factors.get("source_key", "f"))
            choose_correct = (self.rng.random() if self.rng else 0.0) <= self.accuracy
            self.last_choice_correct = choose_correct
            response = source_key if choose_correct else ("j" if source_key == "f" else "f")
            return Action(key=response, rt_s=0.55)
        return Action(key=keys[0], rt_s=0.02)
