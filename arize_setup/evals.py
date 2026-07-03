import os
from openai import OpenAI

_eval_client = OpenAI()
_EVAL_MODEL = "gpt-4o-mini"


def _ask_judge(prompt: str) -> float:
    """Returns 1.0 for A (positive) and 0.0 for B (negative). Returns 0.0 on any error."""
    try:
        resp = _eval_client.chat.completions.create(
            model=_EVAL_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=5,
            temperature=0,
        )
        answer = resp.choices[0].message.content.strip().upper()
        return 1.0 if answer.startswith("A") else 0.0
    except Exception as e:
        print(f"  [eval warning] LLM judge call failed: {e}")
        return 0.0


def coherence_eval(output: dict) -> float:
    """Is the review logically organized and internally consistent?"""
    summary = output.get("executive_summary", "")
    issues = output.get("critical_issues", [])
    prompt = (
        "Is the following PRD review coherent and well-organized? "
        "A coherent review has an executive summary that matches the issues listed, "
        "findings that follow logically from each other, and a verdict consistent with the score.\n\n"
        f"Executive summary: {summary}\n\n"
        f"Critical issues: {issues}\n\n"
        f"Score: {output.get('overall_score')}, Verdict: {output.get('verdict')}\n\n"
        "Answer only A (coherent) or B (incoherent)."
    )
    return _ask_judge(prompt)


def relevance_eval(prd_text: str, output: dict) -> float:
    """Does the review address this specific PRD vs. generic boilerplate feedback?"""
    summary = output.get("executive_summary", "")
    issues = (output.get("critical_issues") or [])[:3]
    prompt = (
        "Does the following PRD review address the specific content of the PRD provided, "
        "or is it generic feedback that could apply to any PRD?\n\n"
        f"PRD excerpt (first 800 chars):\n{prd_text[:800]}\n\n"
        f"Review executive summary: {summary}\n\n"
        f"Top critical issues: {issues}\n\n"
        "Answer only A (relevant — specific to this PRD) or B (generic — could be copy-pasted anywhere)."
    )
    return _ask_judge(prompt)


def actionability_eval(output: dict) -> float:
    """Are the action items specific and implementable without further clarification?"""
    items = output.get("action_items") or []
    item_descriptions = [item.get("description", "") for item in items[:5]]
    prompt = (
        "Are the following action items from a PRD review specific and implementable, "
        "or are they too vague to act on?\n\n"
        f"Action items:\n" + "\n".join(f"- {d}" for d in item_descriptions) + "\n\n"
        "Specific means: a PM or engineer could pick this up and know exactly what to do. "
        "Vague means: 'add more detail' or 'clarify requirements' without saying what specifically.\n\n"
        "Answer only A (actionable) or B (vague)."
    )
    return _ask_judge(prompt)


def has_critical_issues(output: dict) -> bool:
    """True if the review flagged at least one critical issue."""
    return bool(output.get("critical_issues"))


def normalized_score(output: dict) -> float:
    """Overall PRD quality score normalized to 0-1."""
    return float(output.get("overall_score", 0.0)) / 10.0


ALL_EVALUATORS = [
    coherence_eval,
    relevance_eval,
    actionability_eval,
    has_critical_issues,
    normalized_score,
]
