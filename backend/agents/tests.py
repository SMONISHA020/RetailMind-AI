from django.contrib.auth.models import User
from django.test import TestCase

from database.models import AgentConversation
from unittest.mock import patch

from .workflow import run_workflow
from .workflow import analytics as analytics_agent
from .workflow import research as research_agent


class AgentWorkflowTests(TestCase):
    def test_mock_workflow_runs_and_returns_report(self):
        result = run_workflow("Analyze our sales forecast")
        self.assertIn("analytics", result["plan"])
        self.assertIn("predictions", result["plan"])
        self.assertIn("report", result)
        self.assertIn("mock", result["report"]["summary"].lower())

    def test_analytics_agent_returns_controlled_business_summary(self):
        result = analytics_agent({})
        self.assertIn("business", result["analytics"])
        self.assertIn("record_counts", result["analytics"]["business"])

    @patch.dict("os.environ", {"TAVILY_API_KEY": ""})
    def test_research_agent_reports_missing_configuration(self):
        result = research_agent({"query": "retail trends"})
        self.assertEqual(result["research"]["status"], "not_configured")
        self.assertEqual(result["research"]["sources"], [])


class AgentApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="agent-api-test", password="RetailMind-Test-123!")
        self.other = User.objects.create_user(username="agent-other-test", password="RetailMind-Test-123!")
        self.client.login(username="agent-api-test", password="RetailMind-Test-123!")

    def test_chat_and_conversation_detail(self):
        response = self.client.post(
            "/api/agents/chat/",
            {"message": "What are the sales trends?"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        conversation_id = response.json()["id"]
        detail = self.client.get(f"/api/agents/conversations/{conversation_id}/")
        self.assertEqual(detail.status_code, 200)

    def test_conversation_is_not_visible_to_other_user(self):
        conversation = AgentConversation.objects.create(
            user_id=str(self.user.pk),
            messages=[],
        )
        other_client = self.client_class()
        other_client.login(username="agent-other-test", password="RetailMind-Test-123!")
        response = other_client.get(f"/api/agents/conversations/{conversation.pk}/")
        self.assertEqual(response.status_code, 404)

    def test_status_and_missing_key_are_reported(self):
        response = self.client.get("/api/agents/status/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("mode", response.json())
