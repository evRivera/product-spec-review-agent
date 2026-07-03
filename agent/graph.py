from opentelemetry import trace
from openinference.semconv.trace import SpanAttributes
from langgraph.graph import StateGraph, END
from agent.schemas import PRDReviewState
from agent.nodes import (
    extract_structure,
    detect_ambiguity,
    gap_analysis,
    risk_assessment,
    generate_report,
)

workflow = StateGraph(PRDReviewState)

workflow.add_node("extract_structure", extract_structure)
workflow.add_node("detect_ambiguity", detect_ambiguity)
workflow.add_node("gap_analysis", gap_analysis)
workflow.add_node("risk_assessment", risk_assessment)
workflow.add_node("generate_report", generate_report)

workflow.set_entry_point("extract_structure")
workflow.add_edge("extract_structure", "detect_ambiguity")
workflow.add_edge("detect_ambiguity", "gap_analysis")
workflow.add_edge("gap_analysis", "risk_assessment")
workflow.add_edge("risk_assessment", "generate_report")
workflow.add_edge("generate_report", END)

app = workflow.compile()


_tracer = trace.get_tracer("prd-review-agent")


def review_prd(prd_text: str, variant: str = "detailed") -> dict:
    """Run the full 5-step review pipeline. Returns the final LangGraph state."""
    with _tracer.start_as_current_span(f"prd-review ({variant})") as span:
        span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, "CHAIN")
        span.set_attribute("prd_review.variant", variant)
        span.set_attribute("prd_review.prd_char_count", len(prd_text))
        span.set_attribute(SpanAttributes.INPUT_VALUE, prd_text[:2000])
        state = app.invoke({"prd_text": prd_text, "variant": variant})
        final = state.get("final_review", {})
        span.set_attribute("prd_review.overall_score", final.get("overall_score", -1))
        span.set_attribute("prd_review.verdict", final.get("verdict", "unknown"))
        span.set_attribute(SpanAttributes.OUTPUT_VALUE, str(final.get("executive_summary", "")))
        return state
