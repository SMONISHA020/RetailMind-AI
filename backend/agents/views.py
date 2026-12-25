import os

from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from database.models import AgentConversation, BusinessReport

from .memory import append_message, get_conversation
from .workflow import run_workflow


def _conversation_payload(conversation):
    return {
        "id": str(conversation.pk),
        "messages": conversation.messages or [],
        "timestamp": conversation.timestamp.isoformat() if conversation.timestamp else None,
    }


def _owned_conversation(conversation, user):
    return str(conversation.user_id) == str(user.pk)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chat(request):
    message = (request.data.get("message") or "").strip()
    conversation_id = request.data.get("conversation_id")
    if not message:
        return Response({"error": "message is required."}, status=400)

    if conversation_id:
        conversation = get_conversation(conversation_id, request.user)
        if conversation is None:
            return Response({"error": "Conversation not found."}, status=404)
    else:
        conversation = AgentConversation.objects.create(
            user_id=str(request.user.pk),
            messages=[],
        )

    append_message(conversation, "user", message)
    try:
        result = run_workflow(message)
        report = result.get("report", {})
        assistant_content = report.get("summary", "Workflow completed.")
        assistant_content += "\n\nRecommended actions:\n" + "\n".join(
            f"- {item}" for item in report.get("recommended_actions", [])
        )
        append_message(conversation, "assistant", assistant_content)
        conversation.refresh_from_db()
        mode = "mock" if not os.getenv("OPENAI_API_KEY") else "openai-ready"
        payload = _conversation_payload(conversation)
        payload["report"] = report
        payload["mode"] = mode
        payload["workflow"] = {"status": "completed", "agents": result.get("plan", [])}
        return Response(payload)
    except Exception as exc:
        append_message(conversation, "assistant", f"Agent workflow error: {exc}")
        return Response({"error": "Agent workflow failed.", "detail": str(exc),
                         "conversation_id": str(conversation.pk)}, status=500)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def conversations(request):
    items = AgentConversation.objects.filter(user_id=str(request.user.pk))
    return Response([_conversation_payload(item) for item in items])


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def conversation_detail(request, conversation_id):
    conversation = get_conversation(conversation_id, request.user)
    if conversation is None:
        return Response({"error": "Conversation not found."}, status=404)
    return Response(_conversation_payload(conversation))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def agent_status(request):
    return Response({
        "mode": "mock" if not os.getenv("OPENAI_API_KEY") else "openai-ready",
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "agents": [
            {"name": "Business Manager", "status": "ready"},
            {"name": "Analytics", "status": "ready"},
            {"name": "Prediction", "status": "ready"},
            {"name": "Research", "status": "configured" if os.getenv("TAVILY_API_KEY") else "not_configured"},
            {"name": "Strategy", "status": "ready"},
        ],
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def workflow(request):
    question = (request.data.get("question") or "").strip()
    if not question:
        return Response({"error": "question is required."}, status=400)
    try:
        result = run_workflow(question)
        report = result.get("report", {})
        stored = None
        if request.data.get("store_report"):
            import json
            stored = BusinessReport.objects.create(
                title=f"Agent report: {question[:80]}",
                content=json.dumps(report),
            )
        payload = {
            "report": report,
            "mode": "mock" if not os.getenv("OPENAI_API_KEY") else "openai-ready",
            "workflow": {"status": "completed", "agents": result.get("plan", [])},
        }
        if stored:
            payload["stored_report_id"] = str(stored.pk)
        return Response(payload)
    except Exception as exc:
        return Response({"error": "Agent workflow failed.", "detail": str(exc)}, status=500)
