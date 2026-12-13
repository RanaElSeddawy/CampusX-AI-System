
import os
import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

# ==========================================
# 1. PATHS
# ==========================================

DATA_PATH = "dataset/campusx_sensor_data.csv"
RESULT_PATH = "dataset/campusx_ai_results.csv"
MODEL_DIR = "models"

os.makedirs(MODEL_DIR, exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_PATH)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Features appropriate for each device
device_features = {
    "Node_01": [
        "temperature_c",
        "signal_strength_pct",
        "battery_pct"
    ],
    "Node_02": [
        "temperature_c",
        "airflow_mps",
        "fan_speed_rpm",
        "signal_strength_pct",
        "battery_pct"
    ],
    "Node_03": [
        "airflow_mps",
        "voc_ppm",
        "signal_strength_pct",
        "battery_pct"
    ],
    "Node_04": [
        "humidity_pct",
        "signal_strength_pct",
        "battery_pct"
    ],
    "Node_05": [
        "power_kw",
        "signal_strength_pct",
        "battery_pct"
    ]
}

# ==========================================
# 3. TRAIN A MODEL FOR EACH DEVICE
# ==========================================

results = []
models = {}

for device_id, features in device_features.items():

    device_data = df[df["device_id"] == device_id].copy()

    # Use simulated normal records as training baseline
    normal_data = device_data[
        device_data["anomaly"] == 0
    ]

    X_train = normal_data[features]
    X_all = device_data[features]

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("isolation_forest", IsolationForest(
            n_estimators=200,
            contamination=0.03,
            random_state=42
        ))
    ])

    model.fit(X_train)

    # Predict all device records
    predictions = model.predict(X_all)

    # Higher score means more unusual
    scores = -model.decision_function(X_all)

    device_data["predicted_anomaly"] = (
        predictions == -1
    ).astype(int)

    device_data["anomaly_score"] = scores

    results.append(device_data)
    models[device_id] = model

    # ======================================
    # 4. EVALUATE
    # ======================================

    print("\n================================")
    print("Device:", device_id)
    print("================================")

    print("Actual anomalies:",
          device_data["anomaly"].sum())

    print("Predicted anomalies:",
          device_data["predicted_anomaly"].sum())

    print("\nClassification Report:")

    print(classification_report(
        device_data["anomaly"],
        device_data["predicted_anomaly"],
        zero_division=0
    ))

    print("Confusion Matrix:")

    print(confusion_matrix(
        device_data["anomaly"],
        device_data["predicted_anomaly"]
    ))

# ==========================================
# 5. SAVE RESULTS AND MODELS
# ==========================================

final_results = pd.concat(results, ignore_index=True)

final_results.to_csv(
    RESULT_PATH,
    index=False
)

joblib.dump(
    models,
    os.path.join(MODEL_DIR, "campusx_model.pkl")
)

# ==========================================
# 6. FINAL SUMMARY
# ==========================================

print("\n================================")
print("CAMPUSX AI TRAINING COMPLETED")
print("================================")

print("Total records:", len(final_results))

print(
    "Actual anomalies:",
    final_results["anomaly"].sum()
)

print(
    "AI detected anomalies:",
    final_results["predicted_anomaly"].sum()
)

print("Results saved to:", RESULT_PATH)
print("Models saved to:", MODEL_DIR)
