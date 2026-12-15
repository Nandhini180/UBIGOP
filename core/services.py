import io
import json
import os
import tempfile
from datetime import datetime
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

MODEL_DIR = os.path.join(tempfile.gettempdir(), "ubigop_models")
os.makedirs(MODEL_DIR, exist_ok=True)

def parse_csv(uploaded_file):
    return pd.read_csv(io.BytesIO(uploaded_file.read()))

def train_random_forest(frame, target, model_name):
    if target not in frame.columns:
        raise ValueError("Choose a target column that exists in the dataset.")
    data = frame.dropna(subset=[target]).copy()
    X, y = data.drop(columns=[target]), data[target]
    if len(X) < 8 or X.shape[1] < 1:
        raise ValueError("Dataset needs at least 8 complete rows and one feature column.")
    numeric = X.select_dtypes(include=np.number).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    preprocessor = ColumnTransformer([
        ("numeric", Pipeline([("imputer", SimpleImputer(strategy="median"))]), numeric),
        ("categorical", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("encoder", OneHotEncoder(handle_unknown="ignore"))]), categorical),
    ])
    is_classification = y.dtype == "object" or y.nunique() <= min(12, max(2, len(y)//3))
    estimator = RandomForestClassifier(n_estimators=180, random_state=42, class_weight="balanced") if is_classification else RandomForestRegressor(n_estimators=180, random_state=42)
    pipe = Pipeline([("prepare", preprocessor), ("forest", estimator)])
    test_size = 0.25 if len(X) >= 12 else 0.2
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42, stratify=y if is_classification and y.nunique() > 1 else None)
    pipe.fit(X_train, y_train)
    actual, predicted = y_test, pipe.predict(X_test)
    metric = accuracy_score(actual, predicted) if is_classification else r2_score(actual, predicted)
    metric_name = "accuracy" if is_classification else "r2_score"
    transformed_names = pipe.named_steps["prepare"].get_feature_names_out()
    importances = pipe.named_steps["forest"].feature_importances_
    features = sorted(zip(transformed_names, importances), key=lambda v: v[1], reverse=True)[:5]
    safe_name = "".join(c if c.isalnum() else "_" for c in model_name)[:60]
    path = os.path.join(MODEL_DIR, f"{safe_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.joblib")
    joblib.dump(pipe, path)
    return {"name": model_name, "target": target, "task": "classification" if is_classification else "regression", "metric": round(float(metric) * 100, 1), "metric_name": metric_name, "features": [f"{n.replace('numeric__','').replace('categorical__','')} ({v*100:.1f}%)" for n,v in features], "path": path, "rows": len(data), "mae": round(float(mean_absolute_error(actual, predicted)), 2) if not is_classification else None}

def run_prediction(model_meta, fields):
    pipe = joblib.load(model_meta["path"])
    frame = pd.DataFrame([fields])
    result = pipe.predict(frame)[0]
    confidence = None
    if model_meta["task"] == "classification":
        probabilities = pipe.predict_proba(frame)[0]
        confidence = round(float(np.max(probabilities)) * 100, 1)
    return str(result), confidence
