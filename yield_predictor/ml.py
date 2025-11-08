import os
from typing import Dict, Tuple
import joblib
import numpy as np
import pandas as pd
from django.conf import settings
from sklearn.compose import ColumnTransformer
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor

MODEL_DIR = os.path.join(settings.BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "yield_model.joblib")

FEATURES = ["crop_name", "rainfall", "temperature", "fertilizer", "soil_type"]
TARGET = "yield_value"


def ensure_model_dir() -> None:
    os.makedirs(MODEL_DIR, exist_ok=True)


def train_model_from_dataframe(df: pd.DataFrame) -> Dict[str, float]:
    df = df.dropna(subset=FEATURES + [TARGET])
    if df.empty:
        raise ValueError("No training data available after dropping NA.")

    X = df[FEATURES].copy()
    y = df[TARGET].astype(float)

    cat_features = ["crop_name", "fertilizer", "soil_type"]
    num_features = ["rainfall", "temperature"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_features),
            ("num", Pipeline(steps=[("scaler", StandardScaler())]), num_features),
        ]
    )

    model = RandomForestRegressor(n_estimators=200, random_state=42)

    pipe = Pipeline(steps=[("preprocess", preprocessor), ("model", model)])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe.fit(X_train, y_train)

    preds = pipe.predict(X_test)
    metrics = {
        "r2": float(r2_score(y_test, preds)) if len(np.unique(y_test)) > 1 else 0.0,
        "mae": float(mean_absolute_error(y_test, preds)),
        "test_size": int(len(y_test)),
        "train_size": int(len(y_train)),
    }

    ensure_model_dir()
    joblib.dump(pipe, MODEL_PATH)
    return metrics


def model_exists() -> bool:
    return os.path.exists(MODEL_PATH)


def load_model():
    if not model_exists():
        raise FileNotFoundError("Trained model not found. Please train the model first.")
    return joblib.load(MODEL_PATH)


def predict_single(payload: Dict[str, object]) -> float:
    model = load_model()
    X = pd.DataFrame([{
        "crop_name": payload["crop_name"],
        "rainfall": float(payload["rainfall"]),
        "temperature": float(payload["temperature"]),
        "fertilizer": payload["fertilizer"],
        "soil_type": payload["soil_type"],
    }])
    pred = float(model.predict(X)[0])
    return pred
