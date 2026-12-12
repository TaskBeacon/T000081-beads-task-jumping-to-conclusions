from types import SimpleNamespace
from pathlib import Path
import yaml
import pytest
from src.utils import make_evidence_display, resolve_condition, objective_posterior_left, _mixed_composition


def test_plan_and_posterior():
    task = SimpleNamespace(**yaml.safe_load((Path(__file__).parents[1]/"config/config.yaml").read_text(encoding="utf8"))["task"])
    for condition in task.conditions:
        plan = resolve_condition(condition, task)
        assert len(plan.evidence_sequence) == 20
        assert plan.source_key == ("f" if condition.endswith("left") else "j")
        p = plan.majority_probability
        assert _mixed_composition(round(p * 20), "a", "b").count("a") == round(p * 20)
        assert objective_posterior_left(["orange"], p) == pytest.approx(p)
        assert objective_posterior_left(["orange", "blue"], p) == pytest.approx(.5)


def test_forced_last_draw():
    bank = SimpleNamespace(get=str, get_and_format=lambda *a, **kw: "", rebuild=lambda *a, **kw: "")
    assert make_evidence_display(bank, ["orange"]*19, 20)[1] == "evidence_prompt"
    assert make_evidence_display(bank, ["orange"]*20, 20)[1] == "final_prompt"
