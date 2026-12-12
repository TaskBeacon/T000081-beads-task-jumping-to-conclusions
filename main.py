from __future__ import annotations

from contextlib import nullcontext
from functools import partial
from pathlib import Path

import pandas as pd
from psychopy import core
from psyflow import (
    BlockUnit,
    StimBank,
    StimUnit,
    SubInfo,
    TaskSettings,
    context_from_config,
    initialize_exp,
    initialize_triggers,
    load_config,
    parse_task_run_options,
    runtime_context,
)

from src.run_trial import run_trial

MODES = ("human", "qa", "sim")
DEFAULT_CONFIG_BY_MODE = {
    "human": "config/config.yaml",
    "qa": "config/config_qa.yaml",
    "sim": "config/config_scripted_sim.yaml",
}


def run(options):
    root = Path(__file__).resolve().parent
    config = load_config(str(options.config_path))
    output_dir, scope, context = None, nullcontext(), None
    if options.mode in ("qa", "sim"):
        context = context_from_config(task_dir=root, config=config, mode=options.mode)
        output_dir, scope = context.output_dir, runtime_context(context)

    with scope:
        if options.mode == "qa":
            subject = {"subject_id": "qa"}
        elif options.mode == "sim":
            subject = {"subject_id": str(context.session.participant_id or "sim")}
        else:
            subject = SubInfo(config["subform_config"]).collect()

        settings = TaskSettings.from_dict(config["task_config"])
        settings.add_subinfo(subject)
        settings.run_mode = options.mode
        if output_dir is not None:
            settings.save_path = str(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            settings.res_file = str(output_dir / f"{options.mode}_trace.csv")
            settings.log_file = str(output_dir / f"{options.mode}_psychopy.log")
            settings.json_file = str(output_dir / f"{options.mode}_settings.json")

        settings.triggers = config["trigger_config"]
        triggers = (
            initialize_triggers(mock=True)
            if options.mode in ("qa", "sim")
            else initialize_triggers(config)
        )
        win, kb = initialize_exp(settings)
        bank = StimBank(win, config["stim_config"]).preload_all()
        settings.save_to_json()
        triggers.send(settings.triggers.get("experiment_start"))

        StimUnit("instruction", win, kb, runtime=triggers).add_stim(
            bank.get("instruction")
        ).wait_and_continue()

        rows = []
        block = (
            BlockUnit(
                block_id="scored",
                block_idx=0,
                settings=settings,
                window=win,
                keyboard=kb,
                n_trials=len(settings.conditions),
            )
            .generate_conditions(order="sequential")
            .on_start(lambda _: triggers.send(settings.triggers.get("block_start")))
            .on_end(lambda _: triggers.send(settings.triggers.get("block_end")))
            .run_trial(
                partial(
                    run_trial,
                    stim_bank=bank,
                    trigger_runtime=triggers,
                    block_id="scored",
                    block_idx=0,
                )
            )
        )
        block.to_dict(rows)

        completed = [row for row in rows if row.get("response_key")]
        mean_dtd = (
            sum(float(row["draws_to_decision"]) for row in completed) / len(completed)
            if completed
            else None
        )
        extreme_count = sum(bool(row.get("extreme_jtc")) for row in completed)
        StimUnit("good_bye", win, kb, runtime=triggers).add_stim(
            bank.get_and_format(
                "good_bye",
                completed=len(completed),
                mean_dtd=f"{mean_dtd:.2f}" if mean_dtd is not None else "N/A",
                total_trials=len(rows),
                extreme_count=extreme_count,
            )
        ).wait_and_continue(terminate=True)

        triggers.send(settings.triggers.get("experiment_end"))
        pd.DataFrame(rows).to_csv(settings.res_file, index=False)
        triggers.close()
        core.quit()


def main():
    run(
        parse_task_run_options(
            task_root=Path(__file__).resolve().parent,
            description="Run the Beads Task / Jumping-to-Conclusions paradigm",
            default_config_by_mode=DEFAULT_CONFIG_BY_MODE,
            modes=MODES,
        )
    )


if __name__ == "__main__":
    main()
