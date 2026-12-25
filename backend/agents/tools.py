import json
from pathlib import Path

from django.conf import settings


def retrieve_ml_predictions():
    root = Path(settings.BASE_DIR).parent / "machine_learning" / "saved_models"
    output = {}
    for name in ("sales_forecast.json", "customer_segments.json", "churn.json"):
        path = root / name
        output[name] = json.loads(path.read_text()) if path.exists() else None
    return output


def calculate_business_metrics():
    predictions = retrieve_ml_predictions()
    sales = predictions.get("sales_forecast.json") or {}
    return {
        "forecast_points": len(sales.get("predictions", [])),
        "forecast_source": sales.get("source"),
        "segment_count": (predictions.get("customer_segments.json") or {}).get("clusters"),
        "churn_customer_count": len((predictions.get("churn.json") or {}).get("customers", [])),
    }


def retrieve_business_analytics():
    from database.models import Customer, Order, Product, Sale

    orders = list(Order.objects.all())
    sales = list(Sale.objects.all())
    products = list(Product.objects.all())
    customers = list(Customer.objects.all())

    order_totals = [float(order.total_amount) for order in orders]
    sale_revenue = [float(sale.revenue) for sale in sales]
    status_counts = {}
    for order in orders:
        status_counts[order.status] = status_counts.get(order.status, 0) + 1

    product_ids = [str(product.pk) for product in products]
    stock_by_category = {}
    for product in products:
        stock_by_category[product.category] = stock_by_category.get(product.category, 0) + product.stock_quantity

    customer_orders = {}
    for order in orders:
        customer_orders[str(order.customer_id)] = customer_orders.get(str(order.customer_id), 0) + 1

    return {
        "record_counts": {
            "customers": len(customers),
            "orders": len(orders),
            "sales": len(sales),
            "products": len(products),
        },
        "order_statistics": {
            "total_revenue": round(sum(order_totals), 2),
            "average_order_value": round(sum(order_totals) / len(order_totals), 2) if order_totals else 0,
            "statuses": status_counts,
        },
        "sales_statistics": {
            "total_recorded_revenue": round(sum(sale_revenue), 2),
            "record_count": len(sales),
        },
        "inventory": {
            "total_units": sum(product.stock_quantity for product in products),
            "low_stock_products": sum(product.stock_quantity < 10 for product in products),
            "units_by_category": stock_by_category,
        },
        "customer_purchasing": {
            "orders_per_customer_average": round(sum(customer_orders.values()) / len(customer_orders), 2) if customer_orders else 0,
            "customers_with_orders": len(customer_orders),
        },
        "product_ids_available": len(product_ids),
        "source": "mongodb" if any((customers, orders, sales, products)) else "empty",
    }
