import sys
from pathlib import Path

from django.conf import settings
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

PROJECT_ROOT = Path(settings.BASE_DIR).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.models import Order, Sale
from machine_learning.pipeline import (
    performance,
    train_churn,
    train_sales,
    train_segments,
)


def _sale_real_data():
    rows = []
    for sale in Sale.objects.all():
        rows.append({
            "date": sale.sale_date,
            "sales": float(sale.revenue),
        })
    return rows


def _segment_real_data():
    now = None
    grouped = {}
    for order in Order.objects.all():
        customer = str(order.customer_id)
        item = grouped.setdefault(customer, {"total_spend": 0, "frequency": 0, "dates": []})
        item["total_spend"] += float(order.total_amount)
        item["frequency"] += 1
        item["dates"].append(order.order_date)
    if not grouped:
        return None
    import datetime
    now = max((d for v in grouped.values() for d in v["dates"]), default=datetime.datetime.now(datetime.timezone.utc))
    rows = []
    for customer, item in grouped.items():
        dates = item["dates"]
        last = max(dates)
        rows.append({
            "customer_id": customer,
            "total_spend": item["total_spend"],
            "frequency": item["frequency"],
            "average_order_value": item["total_spend"] / item["frequency"],
            "recency": max((now - last).days, 0),
        })
    return rows


def _churn_real_data():
    import datetime
    orders = list(Order.objects.all())
    if len(orders) < 30:
        return None
    latest = max(order.order_date for order in orders)
    prediction_date = latest - datetime.timedelta(days=90)
    grouped = {}
    for order in orders:
        if order.order_date < prediction_date:
            customer = str(order.customer_id)
            item = grouped.setdefault(customer, {"dates": [], "spend": 0})
            item["dates"].append(order.order_date)
            item["spend"] += float(order.total_amount)
    rows = []
    for customer, item in grouped.items():
        future_activity = any(
            str(order.customer_id) == customer
            and prediction_date <= order.order_date <= latest
            for order in orders
        )
        last = max(item["dates"])
        rows.append({
            "customer_id": customer,
            "recency": max((prediction_date - last).days, 0),
            "frequency": len(item["dates"]),
            "total_spend": item["spend"],
            "churn": int(not future_activity),
        })
    return rows if len(rows) >= 30 and len({row["churn"] for row in rows}) == 2 else None


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def sales_forecast(request):
    try:
        if request.method == 'POST' or request.GET.get('train') == '1':
            horizon = min(max(int(request.data.get('horizon', 30)) if request.method == 'POST' else int(request.GET.get('horizon', 30)), 1), 90)
            payload = train_sales(_sale_real_data(), horizon)
        else:
            from machine_learning.pipeline import MODEL_DIR
            import json
            path = MODEL_DIR / "sales_forecast.json"
            payload = json.loads(path.read_text()) if path.exists() else train_sales(_sale_real_data())
        return JsonResponse(payload)
    except Exception as exc:
        return JsonResponse({"error": "Sales forecast unavailable.", "detail": str(exc)}, status=500)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def customer_segments(request):
    try:
        if request.method == 'POST' or request.GET.get('train') == '1':
            payload = train_segments(_segment_real_data())
        else:
            from machine_learning.pipeline import MODEL_DIR
            import json
            path = MODEL_DIR / "customer_segments.json"
            payload = json.loads(path.read_text()) if path.exists() else train_segments(_segment_real_data())
        return JsonResponse(payload)
    except Exception as exc:
        return JsonResponse({"error": "Customer segmentation unavailable.", "detail": str(exc)}, status=500)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def churn_predictions(request):
    try:
        if request.method == 'POST' or request.GET.get('train') == '1':
            payload = train_churn(_churn_real_data())
        else:
            from machine_learning.pipeline import MODEL_DIR
            import json
            path = MODEL_DIR / "churn.json"
            payload = json.loads(path.read_text()) if path.exists() else train_churn(_churn_real_data())
        return JsonResponse(payload)
    except Exception as exc:
        return JsonResponse({"error": "Churn predictions unavailable.", "detail": str(exc)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def model_performance(request):
    try:
        payload = performance()
        return JsonResponse(payload)
    except Exception as exc:
        return JsonResponse({"error": "Model performance unavailable.", "detail": str(exc)}, status=500)
