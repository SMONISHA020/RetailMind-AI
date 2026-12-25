import json
import os
import sys
from pathlib import Path
from typing import TypedDict

from django.conf import settings
from langgraph.graph import END, START, StateGraph

PROJECT_ROOT = Path(settings.BASE_DIR).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class AgentState(TypedDict, total=False):
    query: str
    plan: list
    analytics: dict
    predictions: dict
    research: dict
    strategy: dict
    report: dict
    mode: str
    error: str


def _load_json(name):
    path = PROJECT_ROOT / "machine_learning" / "saved_models" / name
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def manager_plan(state):
    query = (state.get("query") or "").lower()
    plan = ["analytics", "predictions"]
    if any(word in query for word in ("market", "trend", "research", "competitor")):
        plan.append("research")
    plan.append("strategy")
    return {"plan": plan, "mode": "mock" if not os.getenv("OPENAI_API_KEY") else "openai-ready"}


def analytics(state):
    sales = _load_json("sales_forecast.json")
    segments = _load_json("customer_segments.json")
    from .tools import retrieve_business_analytics
    business = retrieve_business_analytics()
    return {"analytics": {
        "summary": "Internal MongoDB and ML summary.",
        "business": business,
        "sales_source": sales.get("source", "unavailable"),
        "segment_count": segments.get("clusters"),
    }}


def predictions(state):
    sales = _load_json("sales_forecast.json")
    segments = _load_json("customer_segments.json")
    churn = _load_json("churn.json")
    return {"predictions": {
        "sales_source": sales.get("source", "unavailable"),
        "forecast_points": len(sales.get("predictions", [])),
        "segment_source": segments.get("source", "unavailable"),
        "churn_source": churn.get("source", "unavailable"),
        "churn_customers": len(churn.get("customers", [])),
    }}


def research(state):
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"research": {
            "status": "not_configured",
            "summary": "External research was not executed. Configure TAVILY_API_KEY to add external findings.",
            "sources": [],
        }}
    try:
        import requests
        response = requests.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": state.get("query", "retail market trends"),
                  "search_depth": "basic", "max_results": 3},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        sources = [{"title": item.get("title"), "url": item.get("url"), "snippet": item.get("content")}
                   for item in data.get("results", [])]
        return {"research": {
            "status": "completed",
            "summary": "External web research returned relevant retail market references.",
            "sources": sources,
        }}
    except Exception as exc:
        return {"research": {
            "status": "error",
            "summary": f"External research failed: {exc}",
            "sources": [],
        }}


def strategy(state):
    prediction_source = state.get("predictions", {}).get("churn_source")
    recommendations = [
        "Review inventory and staffing for the forecast trend.",
        "Prioritize retention outreach for high-risk customer segments.",
        "Validate findings against real data before consequential decisions.",
    ]
    if prediction_source == "demonstration":
        recommendations.append("Treat Phase 4 demonstration predictions as estimates only.")
    return {"strategy": {"recommendations": recommendations,
                         "risks": ["Limited real historical data", "External research availability"]}}


def final_report(state):
    report = {
        "business_question": state.get("query"),
        "data_analysed": state.get("analytics", {}),
        "ml_predictions": state.get("predictions", {}),
        "research_findings": state.get("research", {}),
        "risks": state.get("strategy", {}).get("risks", []),
        "recommended_actions": state.get("strategy", {}).get("recommendations", []),
    }
    summary = (
        "Mock multi-agent result (no OpenAI key configured). "
        "Internal artifacts were summarized and should be validated against real business data."
    )
    if state.get("mode") != "mock":
        try:
            from langchain_openai import ChatOpenAI
            model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)
            response = model.invoke(
                "Summarize this RetailMind agent report in 3 concise sentences; "
                "label it as AI-generated and avoid unsupported claims.\n"
                + json.dumps(report)
            )
            summary = "OpenAI-generated summary: " + str(getattr(response, "content", response))
        except Exception as exc:
            summary = f"OpenAI request failed; controlled mock summary retained. Error: {exc}"
    report["summary"] = summary
    return {"report": report}


def route(state):
    return "analytics"


def build_workflow():
    graph = StateGraph(AgentState)
    graph.add_node("manager_plan", manager_plan)
    graph.add_node("analytics", analytics)
    graph.add_node("predictions", predictions)
    graph.add_node("research", research)
    graph.add_node("strategy", strategy)
    graph.add_node("final_report", final_report)

    graph.add_edge(START, "manager_plan")
    graph.add_conditional_edges("manager_plan", route,
                                {"analytics": "analytics", "predictions": "predictions"})
    graph.add_edge("analytics", "predictions")
    graph.add_conditional_edges(
        "predictions",
        lambda state: "research" if "research" in state.get("plan", []) else "strategy",
        {"research": "research", "strategy": "strategy"},
    )
    graph.add_edge("research", "strategy")
    graph.add_edge("strategy", "final_report")
    graph.add_edge("final_report", END)
    return graph.compile()


def run_workflow(query):
    result = build_workflow().invoke({"query": query})
    return result
