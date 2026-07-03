import json
from openai import OpenAI
from agent.prompts import get_prompt
from agent.schemas import (
    PRDReviewState,
    ExtractedStructure,
    AmbiguityReport,
    GapAnalysis,
    RiskAssessment,
    StructuredReview,
)

client = OpenAI()
MODEL = "gpt-4o-mini"


def _parse(response, model_class):
    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise ValueError(f"OpenAI returned null parsed output for {model_class.__name__}")
    return parsed


def extract_structure(state: PRDReviewState) -> dict:
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_prompt("step1", state["variant"])},
            {"role": "user", "content": f"PRD to review:\n\n{state['prd_text']}"},
        ],
        response_format=ExtractedStructure,
    )
    result = _parse(response, ExtractedStructure)
    return {"extracted_structure": result.model_dump()}


def detect_ambiguity(state: PRDReviewState) -> dict:
    structure_context = json.dumps(state["extracted_structure"], indent=2)
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_prompt("step2", state["variant"])},
            {
                "role": "user",
                "content": (
                    f"Extracted structure:\n{structure_context}\n\n"
                    f"Full PRD text:\n\n{state['prd_text']}"
                ),
            },
        ],
        response_format=AmbiguityReport,
    )
    result = _parse(response, AmbiguityReport)
    return {"ambiguity_report": result.model_dump()}


def gap_analysis(state: PRDReviewState) -> dict:
    structure_context = json.dumps(state["extracted_structure"], indent=2)
    ambiguity_context = json.dumps(state["ambiguity_report"], indent=2)
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_prompt("step3", state["variant"])},
            {
                "role": "user",
                "content": (
                    f"Extracted structure:\n{structure_context}\n\n"
                    f"Ambiguity report:\n{ambiguity_context}\n\n"
                    f"Full PRD text:\n\n{state['prd_text']}"
                ),
            },
        ],
        response_format=GapAnalysis,
    )
    result = _parse(response, GapAnalysis)
    return {"gap_analysis": result.model_dump()}


def risk_assessment(state: PRDReviewState) -> dict:
    structure_context = json.dumps(state["extracted_structure"], indent=2)
    gaps_context = json.dumps(state["gap_analysis"], indent=2)
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_prompt("step4", state["variant"])},
            {
                "role": "user",
                "content": (
                    f"Extracted structure:\n{structure_context}\n\n"
                    f"Gap analysis:\n{gaps_context}\n\n"
                    f"Full PRD text:\n\n{state['prd_text']}"
                ),
            },
        ],
        response_format=RiskAssessment,
    )
    result = _parse(response, RiskAssessment)
    return {"risk_assessment": result.model_dump()}


def generate_report(state: PRDReviewState) -> dict:
    all_context = json.dumps(
        {
            "extracted_structure": state["extracted_structure"],
            "ambiguity_report": state["ambiguity_report"],
            "gap_analysis": state["gap_analysis"],
            "risk_assessment": state["risk_assessment"],
        },
        indent=2,
    )
    response = client.beta.chat.completions.parse(
        model=MODEL,
        messages=[
            {"role": "system", "content": get_prompt("step5", state["variant"])},
            {
                "role": "user",
                "content": (
                    f"Analysis from all prior steps:\n{all_context}\n\n"
                    f"Original PRD text:\n\n{state['prd_text']}"
                ),
            },
        ],
        response_format=StructuredReview,
    )
    result = _parse(response, StructuredReview)
    return {"final_review": result.model_dump()}
