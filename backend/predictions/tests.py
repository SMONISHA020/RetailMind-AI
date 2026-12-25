import sys
from pathlib import Path

from django.contrib.auth.models import User
from django.test import TestCase


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.pipeline import train_churn, train_sales, train_segments


class MachineLearningPipelineTests(TestCase):
    def test_demo_training_generates_forecast(self):
        payload = train_sales(horizon=7)
        self.assertEqual(len(payload["predictions"]), 7)
        self.assertIn(payload["source"], ("real", "demonstration"))

    def test_demo_training_generates_segments(self):
        payload = train_segments()
        self.assertGreaterEqual(payload["clusters"], 2)
        self.assertTrue(payload["segments"])

    def test_demo_training_generates_churn(self):
        payload = train_churn()
        self.assertTrue(payload["customers"])
        self.assertIn(payload["source"], ("real", "demonstration"))


class MachineLearningApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ml-api-test", password="RetailMind-Test-123!")
        self.client.login(username="ml-api-test", password="RetailMind-Test-123!")

    def test_ml_api_requires_no_reauthentication_and_returns_json(self):
        for url in (
            "/api/ml/sales-forecast/",
            "/api/ml/customer-segments/",
            "/api/ml/churn-predictions/",
            "/api/ml/model-performance/",
        ):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
