import json
from datetime import timedelta
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "saved_models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def synthetic_sales(days=180):
    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-07-01", periods=days, freq="D")
    trend = np.linspace(900, 1450, days)
    seasonal = 180 * np.sin(np.arange(days) * 2 * np.pi / 7)
    noise = rng.normal(0, 90, days)
    return pd.DataFrame({"date": dates, "sales": np.maximum(trend + seasonal + noise, 0)})


def synthetic_customers(count=240):
    rng = np.random.default_rng(7)
    return pd.DataFrame({
        "customer_id": [f"demo-{i}" for i in range(count)],
        "total_spend": rng.gamma(3.5, 420, count),
        "frequency": rng.poisson(5, count) + 1,
        "average_order_value": rng.gamma(3, 85, count),
        "recency": rng.integers(1, 365, count),
    })


def synthetic_churn(count=500):
    rng = np.random.default_rng(11)
    recency = rng.integers(1, 365, count)
    frequency = rng.poisson(4, count)
    spend = rng.gamma(3, 300, count)
    # Explicit demo inactivity rule: 90+ days since purchase, adjusted by weak behavior signals.
    probability = 1 / (1 + np.exp(-(0.018 * recency - 0.08 * frequency - 0.0007 * spend - 1)))
    churn = rng.binomial(1, probability)
    return pd.DataFrame({
        "customer_id": [f"demo-{i}" for i in range(count)],
        "recency": recency,
        "frequency": frequency,
        "total_spend": spend,
        "churn": churn,
    })


def load_sales(real_sales=None):
    if real_sales is not None:
        frame = pd.DataFrame(real_sales)
        if not frame.empty and {"date", "sales"}.issubset(frame.columns):
            frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
            frame["sales"] = pd.to_numeric(frame["sales"], errors="coerce")
            frame = frame.dropna(subset=["date", "sales"])
            grouped = frame.groupby("date", as_index=False)["sales"].sum()
            if len(grouped) >= 14:
                return grouped, "real"
    return synthetic_sales(), "demonstration"


def train_sales(real_sales=None, horizon=30):
    data, source = load_sales(real_sales)
    data = data.sort_values("date").copy()
    data["day"] = (data["date"] - data["date"].min()).dt.days
    data["dow"] = data["date"].dt.dayofweek
    data["month"] = data["date"].dt.month
    data["lag_1"] = data["sales"].shift(1)
    data["lag_7"] = data["sales"].shift(7)
    data = data.dropna()
    features = ["day", "dow", "month", "lag_1", "lag_7"]
    if len(data) < 14:
        data, source = synthetic_sales(), "demonstration"
        data["day"] = (data["date"] - data["date"].min()).dt.days
        data["dow"] = data["date"].dt.dayofweek
        data["month"] = data["date"].dt.month
        data["lag_1"] = data["sales"].shift(1)
        data["lag_7"] = data["sales"].shift(7)
        data = data.dropna()

    X, y = data[features], data["sales"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, shuffle=False)
    models = {
        "linear_regression": LinearRegression(),
        "random_forest": RandomForestRegressor(n_estimators=100, random_state=42),
    }
    results = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        results[name] = {
            "MAE": float(mean_absolute_error(y_test, pred)),
            "RMSE": float(np.sqrt(mean_squared_error(y_test, pred))),
            "R2": float(r2_score(y_test, pred)) if len(y_test) > 1 else None,
        }
    selected_name = min(results, key=lambda n: results[n]["MAE"])
    selected = models[selected_name]
    joblib.dump(selected, MODEL_DIR / "sales_forecast.joblib")

    last = data.iloc[-1].copy()
    predictions = []
    lag_1 = float(last["sales"])
    lag_7_values = list(data["sales"].tail(7).astype(float))
    for i in range(1, horizon + 1):
        future_date = data["date"].max() + timedelta(days=i)
        row = pd.DataFrame([{
            "day": (future_date - data["date"].min()).days,
            "dow": future_date.dayofweek,
            "month": future_date.month,
            "lag_1": lag_1,
            "lag_7": lag_7_values[-7] if lag_7_values else lag_1,
        }])
        value = max(float(selected.predict(row)[0]), 0)
        predictions.append({"date": future_date.date().isoformat(), "sales": round(value, 2)})
        lag_7_values.append(value)
        lag_1 = value
    payload = {"source": source, "model": selected_name, "metrics": results, "predictions": predictions}
    (MODEL_DIR / "sales_forecast.json").write_text(json.dumps(payload))
    return payload


def train_segments(real_customers=None):
    data = pd.DataFrame(real_customers) if real_customers else synthetic_customers()
    source = "real" if real_customers and len(real_customers) >= 12 else "demonstration"
    features = ["total_spend", "frequency", "average_order_value", "recency"]
    available = [c for c in features if c in data.columns]
    data = data[available].apply(pd.to_numeric, errors="coerce").dropna()
    if len(data) < 12:
        data = synthetic_customers()[features]
        source = "demonstration"
    scaler = StandardScaler()
    scaled = scaler.fit_transform(data)
    k = 3 if len(data) >= 30 else min(2, len(data))
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(scaled)
    data = data.copy()
    data["cluster"] = labels
    summaries = []
    for cluster in sorted(data["cluster"].unique()):
        group = data[data["cluster"] == cluster]
        summaries.append({
            "cluster": int(cluster),
            "count": int(len(group)),
            "average_spend": round(float(group["total_spend"].mean()), 2),
            "average_frequency": round(float(group["frequency"].mean()), 2),
            "average_order_value": round(float(group["average_order_value"].mean()), 2),
            "average_recency": round(float(group["recency"].mean()), 2),
        })
    joblib.dump({"model": model, "scaler": scaler}, MODEL_DIR / "customer_segments.joblib")
    payload = {"source": source, "clusters": k, "segments": summaries,
               "points": [{"x": float(scaled[i, 0]), "y": float(scaled[i, 1]), "cluster": int(labels[i])}
                          for i in range(len(scaled))]}
    (MODEL_DIR / "customer_segments.json").write_text(json.dumps(payload))
    return payload


def train_churn(real_customers=None):
    data = pd.DataFrame(real_customers) if real_customers else synthetic_churn()
    source = "real" if real_customers and len(real_customers) >= 30 else "demonstration"
    features = ["recency", "frequency", "total_spend"]
    if not real_customers or not {"recency", "frequency", "total_spend", "churn"}.issubset(data.columns):
        data = synthetic_churn()
        source = "demonstration"
    data = data.dropna(subset=features + ["churn"])
    X, y = data[features], data["churn"].astype(int)
    if y.nunique() < 2 or len(data) < 30:
        data = synthetic_churn()
        source = "demonstration"
        X, y = data[features], data["churn"].astype(int)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.25, stratify=y, random_state=42)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    models = {
        "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
        "random_forest": RandomForestClassifier(n_estimators=150, random_state=42),
    }
    results = {}
    predictions = {}
    for name, model in models.items():
        fitted = model.fit(X_train_scaled if name == "logistic_regression" else X_train, y_train)
        test_features = X_test_scaled if name == "logistic_regression" else X_test
        pred = fitted.predict(test_features)
        prob = fitted.predict_proba(test_features)[:, 1]
        results[name] = {
            "accuracy": float(accuracy_score(y_test, pred)),
            "precision": float(precision_score(y_test, pred, zero_division=0)),
            "recall": float(recall_score(y_test, pred, zero_division=0)),
            "f1": float(f1_score(y_test, pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, prob)) if len(np.unique(y_test)) > 1 else None,
        }
        predictions[name] = prob
    selected_name = max(results, key=lambda n: results[n]["f1"])
    selected = models[selected_name]
    joblib.dump({"model": selected, "scaler": scaler, "selected": selected_name}, MODEL_DIR / "churn.joblib")

    all_features = scaler.transform(X) if selected_name == "logistic_regression" else X
    probs = selected.predict_proba(all_features)[:, 1]
    risk = []
    for customer, probability in zip(data["customer_id"], probs):
        level = "High" if probability >= .7 else "Medium" if probability >= .4 else "Low"
        risk.append({"customer_id": str(customer), "probability": round(float(probability), 4), "risk": level})
    rule = (
        "Real-data 90-day observation: features use activity before the prediction date; churn is no activity in the following 90-day observation window."
        if source == "real"
        else "Demonstration inactivity rule: no activity for 90+ days; features are calculated before a fixed observation/prediction date."
    )
    payload = {"source": source, "model": selected_name, "metrics": results, "customers": risk,
               "labels": {"rule": rule}}
    (MODEL_DIR / "churn.json").write_text(json.dumps(payload))
    return payload


def performance():
    payload = {}
    for name in ("sales_forecast", "customer_segments", "churn"):
        path = MODEL_DIR / f"{name}.json"
        payload[name] = json.loads(path.read_text()) if path.exists() else None
    return payload
