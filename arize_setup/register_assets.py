"""
Register prompts and evaluators with Arize AX so they appear in the UI.

Usage:
    python arize_setup/register_assets.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()

from arize import ArizeClient
from arize._generated.api_client.models.input_variable_format import InputVariableFormat
from arize._generated.api_client.models.llm_provider import LlmProvider
from arize._generated.api_client.models.llm_message import LLMMessage
from arize._generated.api_client.models.message_role import MessageRole
from arize._generated.api_client.models.invocation_params import InvocationParams
from arize._generated.api_client.models.template_config import TemplateConfig
from arize._generated.api_client.models.evaluator_llm_config import EvaluatorLlmConfig
from arize._generated.api_client.models.ai_integration_provider import AiIntegrationProvider
from arize._generated.api_client.models.custom_code_config import CustomCodeConfig
from arize._generated.api_client.models.optimization_direction import OptimizationDirection
from arize._generated.api_client.models.data_granularity import DataGranularity
from arize._generated.api_client.models.provider_params import ProviderParams

from agent.prompts import PROMPTS

SPACE_ID = os.environ["ARIZE_SPACE_ID"]
MODEL = "gpt-4o-mini"
AI_INTEGRATION_NAME = "openai-prd-review"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _system_message(content: str) -> LLMMessage:
    return LLMMessage(role=MessageRole.SYSTEM, content=content)


def _register_prompt(client: ArizeClient, name: str, system_text: str, description: str):
    try:
        result = client.prompts.create(
            space=SPACE_ID,
            name=name,
            description=description,
            commit_message="initial registration",
            input_variable_format=InputVariableFormat.F_STRING,
            provider=LlmProvider.OPEN_AI,
            model=MODEL,
            messages=[_system_message(system_text)],
            invocation_params=InvocationParams(temperature=0.0),
        )
        print(f"  Created prompt '{name}' — id={result.id}")
    except Exception as e:
        print(f"  Skipped prompt '{name}' (may already exist): {e}")


def _get_or_create_ai_integration(client: ArizeClient) -> str:
    """Return an OpenAI AI integration ID, creating one if none exists."""
    integrations = client.ai_integrations.list(space=SPACE_ID)
    for ai in integrations.ai_integrations:
        if ai.name == AI_INTEGRATION_NAME:
            print(f"  Using existing AI integration '{ai.name}' — id={ai.id}")
            return ai.id
    result = client.ai_integrations.create(
        name=AI_INTEGRATION_NAME,
        provider=AiIntegrationProvider.OPENAI,
        api_key=os.environ["OPENAI_API_KEY"],
        model_names=[MODEL],
    )
    print(f"  Created AI integration '{AI_INTEGRATION_NAME}' — id={result.id}")
    return result.id


def _register_template_evaluator(
    client: ArizeClient,
    name: str,
    description: str,
    template: str,
    ai_integration_id: str,
):
    """LLM-as-judge evaluator using a template prompt."""
    try:
        result = client.evaluators.create_template_evaluator(
            space=SPACE_ID,
            name=name,
            description=description,
            commit_message="initial registration",
            template_config=TemplateConfig(
                name=name,
                template=template,
                include_explanations=False,
                use_function_calling_if_available=False,
                classification_choices={"A": 1, "B": 0},
                direction=OptimizationDirection.MAXIMIZE,
                data_granularity=DataGranularity.SPAN,
                llm_config=EvaluatorLlmConfig(
                    ai_integration_id=ai_integration_id,
                    model_name=MODEL,
                    invocation_parameters=InvocationParams(temperature=0),
                    provider_parameters=ProviderParams(),
                ),
            ),
        )
        print(f"  Created template evaluator '{name}' — id={result.id}")
    except Exception as e:
        print(f"  Skipped evaluator '{name}' (may already exist): {e}")


def _register_code_evaluator(
    client: ArizeClient,
    name: str,
    description: str,
    code: str,
    variables: list[str],
):
    """Deterministic evaluator using inline Python code."""
    try:
        result = client.evaluators.create_code_evaluator(
            space=SPACE_ID,
            name=name,
            description=description,
            commit_message="initial registration",
            code_config=CustomCodeConfig(
                type="custom",
                name=name,
                code=code,
                variables=variables,
                data_granularity=DataGranularity.SPAN,
            ),
        )
        print(f"  Created code evaluator '{name}' — id={result.id}")
    except Exception as e:
        print(f"  Skipped evaluator '{name}' (may already exist): {e}")


# ── Step 1: Register prompts ──────────────────────────────────────────────────

STEP_DESCRIPTIONS = {
    "step1": "Extract structural components from the PRD",
    "step2": "Detect ambiguity in the PRD",
    "step3": "Identify gaps in the PRD",
    "step4": "Assess implementation risks",
    "step5": "Synthesize the final review report",
}


def register_prompts(client: ArizeClient):
    print("\n── Registering prompts ──────────────────────────────────────────")
    for (variant, step), text in sorted(PROMPTS.items()):
        name = f"prd-review-{step}-{variant}"
        description = f"{STEP_DESCRIPTIONS[step]} ({variant} variant)"
        _register_prompt(client, name, text, description)


# ── Step 2: Register evaluators ───────────────────────────────────────────────

# Template strings for the three LLM-judge evaluators.
# {{output}} and {{prd_text}} are Arize template variables.

COHERENCE_TEMPLATE = """\
Is the following PRD review coherent and well-organized?
A coherent review has an executive summary that matches the issues listed,
findings that follow logically from each other, and a verdict consistent with the score.

Executive summary: {executive_summary}

Critical issues: {critical_issues}

Score: {overall_score}, Verdict: {verdict}

Answer only A (coherent) or B (incoherent)."""

RELEVANCE_TEMPLATE = """\
Does the following PRD review address the specific content of the PRD provided,
or is it generic feedback that could apply to any PRD?

PRD excerpt (first 800 chars):
{prd_text}

Review executive summary: {executive_summary}

Top critical issues: {critical_issues}

Answer only A (relevant — specific to this PRD) or B (generic — could be copy-pasted anywhere)."""

ACTIONABILITY_TEMPLATE = """\
Are the following action items from a PRD review specific and implementable,
or are they too vague to act on?

Action items:
{action_items}

Specific means: a PM or engineer could pick this up and know exactly what to do.
Vague means: 'add more detail' or 'clarify requirements' without saying what specifically.

Answer only A (actionable) or B (vague)."""

# Inline Python for deterministic evaluators.
HAS_CRITICAL_ISSUES_CODE = """\
def evaluate(output):
    issues = output.get("critical_issues") if isinstance(output, dict) else []
    return 1.0 if issues else 0.0
"""

NORMALIZED_SCORE_CODE = """\
def evaluate(output):
    score = output.get("overall_score", 0.0) if isinstance(output, dict) else 0.0
    return float(score) / 10.0
"""


def register_evaluators(client: ArizeClient):
    print("\n── Registering evaluators ───────────────────────────────────────")
    ai_integration_id = _get_or_create_ai_integration(client)

    _register_template_evaluator(
        client,
        name="coherence",
        description="Is the review logically organized and internally consistent?",
        template=COHERENCE_TEMPLATE,
        ai_integration_id=ai_integration_id,
    )
    _register_template_evaluator(
        client,
        name="relevance",
        description="Does the review address this specific PRD vs. generic boilerplate?",
        template=RELEVANCE_TEMPLATE,
        ai_integration_id=ai_integration_id,
    )
    _register_template_evaluator(
        client,
        name="actionability",
        description="Are the action items specific and implementable?",
        template=ACTIONABILITY_TEMPLATE,
        ai_integration_id=ai_integration_id,
    )
    # has_critical_issues and normalized_score are deterministic (no LLM needed)
    # and require a custom code evaluator, which needs a paid Arize plan.
    # They run locally via experiments/runner.py and show up as eval columns there.
    print("  Skipping code evaluators (has_critical_issues, normalized_score) — "
          "requires a paid Arize plan; scores still appear in experiment results.")


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    client = ArizeClient(api_key=os.environ["ARIZE_API_KEY"])
    register_prompts(client)
    register_evaluators(client)
    print("\nDone. Check the Prompts and Evaluators tabs in the Arize AX UI.")


if __name__ == "__main__":
    main()
