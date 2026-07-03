"""
Development workflow: upload dataset, run experiments, evaluate with Arize AX.

Usage:
    python experiments/runner.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()

import pandas as pd
from arize.experiments import EvaluationResult
from arize.experiments.evaluators.utils import create_evaluator

from arize_setup.arize_client import get_arize_client
from arize_setup.tracing import setup_arize_tracing
from arize_setup.evals import (
    coherence_eval,
    relevance_eval,
    actionability_eval,
    has_critical_issues,
    normalized_score,
)
from agent.graph import review_prd
from data.eval_dataset import EVAL_DATASET

SPACE_ID = os.environ["ARIZE_SPACE_ID"]
DATASET_NAME = "prd-eval-dataset"


# ── Dataset ───────────────────────────────────────────────────────────────────

def upload_dataset(name: str = DATASET_NAME) -> object:
    """Upload the 5-PRD eval dataset to Arize AX. Safe to call once; errors if name exists."""
    client = get_arize_client()
    df = pd.DataFrame([
        {
            "prd_name": e["prd_name"],
            "quality": e["quality"],
            "prd_text": e["prd_text"],
            "expected_score_min": e["expected_score_min"],
            "expected_score_max": e["expected_score_max"],
        }
        for e in EVAL_DATASET
    ])
    dataset = client.datasets.create(name=name, space=SPACE_ID, examples=df)
    print(f"Dataset uploaded: {dataset.id}")
    print(f"  View at: app.arize.com → Datasets tab → '{name}'")
    return dataset


# ── Task ──────────────────────────────────────────────────────────────────────

def make_task(variant: str):
    """Return an ExperimentTask callable for a given prompt variant.

    Each call invokes review_prd(), which is auto-traced to Arize AX
    via LangChainInstrumentor.
    """
    def task(dataset_row: dict) -> dict:
        prd_text = dataset_row.get("prd_text", "")
        state = review_prd(prd_text, variant=variant)
        final = state["final_review"]
        return {**final, "variant": variant}

    task.__name__ = f"prd_review_{variant}"
    return task


def _parse_output(raw) -> dict:
    """Coerce the task output to a dict (may arrive as JSON string or None)."""
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            return json.loads(raw)
        except Exception:
            return {}
    return {}


# ── Evaluators ──────────────────────────────────────────────────────────────
# Wrap the plain scoring functions as Arize evaluators. The SDK injects the
# task `output` (and `dataset_row`) by parameter name. We return a full
# EvaluationResult with a non-null label/explanation — an all-null reserved
# eval.<name>.label/explanation column is rejected by the Flight server.

def _result(score: float) -> EvaluationResult:
    return EvaluationResult(
        score=score,
        label="pass" if score >= 0.5 else "fail",
        explanation=f"score={score:.2f}",
    )


@create_evaluator(name="coherence")
def coherence(output) -> EvaluationResult:
    return _result(coherence_eval(_parse_output(output)))


@create_evaluator(name="relevance")
def relevance(output, dataset_row) -> EvaluationResult:
    return _result(relevance_eval(dataset_row.get("prd_text", ""), _parse_output(output)))


@create_evaluator(name="actionability")
def actionability(output) -> EvaluationResult:
    return _result(actionability_eval(_parse_output(output)))


@create_evaluator(name="has_critical_issues")
def critical_issues(output) -> EvaluationResult:
    return _result(float(has_critical_issues(_parse_output(output))))


@create_evaluator(name="normalized_score")
def norm_score(output) -> EvaluationResult:
    return _result(normalized_score(_parse_output(output)))


EVALUATORS = [coherence, relevance, actionability, critical_issues, norm_score]


# ── Experiment runner ─────────────────────────────────────────────────────────

def run_experiment(variant: str, dataset_name: str = DATASET_NAME):
    """Run one prompt variant as an Arize AX Experiment on the eval dataset.

    The task runs the review pipeline on each PRD; the evaluators score every
    run and are uploaded as eval.<name>.score columns visible in the Arize UI.
    """
    from datetime import datetime
    client = get_arize_client()
    timestamp = datetime.now().strftime("%m%d_%H%M")
    experiment_name = f"prd_review_{variant}_{timestamp}"

    print(f"Running experiment '{experiment_name}'...")
    experiment, results_df = client.experiments.run(
        name=experiment_name,
        dataset=dataset_name,
        space=SPACE_ID,
        task=make_task(variant),
        evaluators=EVALUATORS,
        concurrency=1,  # avoid rate-limiting parallel OpenAI calls
    )

    if experiment is None:
        print("Experiment upload failed — check Arize credentials.")
        return None, results_df

    # Surface eval.<name>.score columns under friendly names for local display.
    rename = {
        f"eval.{name}.score": name
        for name in ("coherence", "relevance", "actionability",
                     "has_critical_issues", "normalized_score")
    }
    results_df = results_df.rename(columns=rename)

    print(f"Experiment complete: {experiment.id}")
    print(f"  View at: app.arize.com → Experiments → '{experiment_name}'")
    display_cols = [c for c in ("coherence", "relevance", "actionability", "normalized_score")
                    if c in results_df.columns]
    if display_cols:
        print(results_df[display_cols].to_string())

    return experiment, results_df


def main():
    setup_arize_tracing(model_id="product-spec-review")

    print("Step 1: Upload dataset")
    try:
        upload_dataset()
    except Exception as e:
        print(f"  Dataset may already exist, skipping: {e}")

    print("\nStep 2: Run 'detailed' variant experiment")
    run_experiment("detailed")

    print("\nStep 3: Run 'terse' variant experiment")
    run_experiment("terse")

    print("\nDone. Compare both experiments at: app.arize.com → Experiments tab")


if __name__ == "__main__":
    main()
