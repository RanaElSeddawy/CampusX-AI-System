
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# ==========================================
# 1. SETTINGS
# ==========================================

np.random.seed(42)

DAYS = 30
INTERVAL_MINUTES = 5
START_DATE = datetime(2026, 1, 1)

# ==========================================
# 2. CAMPUSX DEVICES
# ==========================================

devices = [
    {
        "device_id": "Node_01",
        "device_type": "Server Core",
        "lab_id": "Lab_1"
    },
    {
        "device_id": "Node_02",
        "device_type": "HVAC Controller",
        "lab_id": "Lab_2"
    },
    {
        "device_id": "Node_03",
        "device_type": "Fume Hood",
        "lab_id": "Lab_3"
    },
    {
        "device_id": "Node_04",
        "device_type": "Humidity Sensor",
        "lab_id": "Lab_1"
    },
    {
        "device_id": "Node_05",
        "device_type": "Power Bus",
        "lab_id": "Lab_2"
    }
]

# ==========================================
# 3. GENERATE SENSOR DATA
# ==========================================

records = []

total_readings = DAYS * 24 * 60 // INTERVAL_MINUTES

for device in devices:

    for i in range(total_readings):

        timestamp = START_DATE + timedelta(
            minutes=i * INTERVAL_MINUTES
        )

        hour = timestamp.hour

        # Daily temperature pattern
        daily_effect = 2 * np.sin(
            2 * np.pi * hour / 24
        )

        temperature = 24 + daily_effect + np.random.normal(0, 0.5)
        humidity = 48 + np.random.normal(0, 2)
        power = 3.2 + np.random.normal(0, 0.25)
        airflow = 2.4 + np.random.normal(0, 0.15)
        voc = 120 + np.random.normal(0, 10)

        fan_speed = 1420 + np.random.normal(0, 40)
        occupancy = np.random.randint(0, 31)

        signal = np.random.randint(85, 101)
        battery = max(0, 95 - (i / total_readings * 5)
                      + np.random.normal(0, 1))

        anomaly = 0
        anomaly_type = "Normal"

        # ==================================
        # 4. DEVICE-SPECIFIC READINGS
        # ==================================

        if device["device_id"] == "Node_01":
            humidity = np.nan
            power = np.nan
            airflow = np.nan
            voc = np.nan
            fan_speed = np.nan

        elif device["device_id"] == "Node_02":
            humidity = np.nan
            voc = np.nan
            airflow = max(0, airflow)

        elif device["device_id"] == "Node_03":
            temperature = np.nan
            humidity = np.nan
            power = np.nan
            fan_speed = np.nan
            occupancy = np.nan

        elif device["device_id"] == "Node_04":
            temperature = np.nan
            power = np.nan
            airflow = np.nan
            voc = np.nan
            fan_speed = np.nan
            occupancy = np.nan

        elif device["device_id"] == "Node_05":
            temperature = np.nan
            humidity = np.nan
            airflow = np.nan
            voc = np.nan
            fan_speed = np.nan
            occupancy = np.nan

        # ==================================
        # 5. SIMULATED ANOMALIES
        # ==================================

        if np.random.random() < 0.025:

            anomaly = 1

            if device["device_id"] in ["Node_01", "Node_02"]:
                temperature = 35 + np.random.normal(0, 1)
                anomaly_type = "High Temperature"

            elif device["device_id"] == "Node_03":
                airflow = 0.3 + np.random.normal(0, 0.05)
                anomaly_type = "Low Airflow"

            elif device["device_id"] == "Node_04":
                humidity = 85 + np.random.normal(0, 2)
                anomaly_type = "High Humidity"

            elif device["device_id"] == "Node_05":
                power = 6.5 + np.random.normal(0, 0.3)
                anomaly_type = "Power Surge"

        records.append({
            "timestamp": timestamp,
            "device_id": device["device_id"],
            "device_type": device["device_type"],
            "lab_id": device["lab_id"],
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "power_kw": power,
            "airflow_mps": airflow,
            "voc_ppm": voc,
            "fan_speed_rpm": fan_speed,
            "occupancy_count": occupancy,
            "signal_strength_pct": signal,
            "battery_pct": battery,
            "anomaly": anomaly,
            "anomaly_type": anomaly_type
        })

# ==========================================
# 6. SAVE DATASET
# ==========================================

df = pd.DataFrame(records)

os.makedirs("dataset", exist_ok=True)

output_path = os.path.join(
    "dataset",
    "campusx_sensor_data.csv"
)

df.to_csv(output_path, index=False)

print("CampusX Dataset Generated Successfully!")
print("----------------------------------------")
print("Total Records:", len(df))
print("Total Devices:", df["device_id"].nunique())
print("Normal Records:", (df["anomaly"] == 0).sum())
print("Anomaly Records:", (df["anomaly"] == 1).sum())
print("Saved To:", output_path)
print("----------------------------------------")
print(df.head())
