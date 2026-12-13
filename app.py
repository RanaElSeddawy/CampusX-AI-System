
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(
    BASE_DIR, "dataset", "campusx_ai_results.csv"
)

def load_data():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError("AI results CSV was not found")

    df = pd.read_csv(CSV_PATH)

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )

    return df


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.route("/api/dashboard")
def dashboard():
    try:
        df = load_data()

        total_devices = (
            int(df["device_id"].nunique())
            if "device_id" in df.columns else 0
        )

        detected = (
            df["predicted_anomaly"].fillna(0).astype(int)
            if "predicted_anomaly" in df.columns
            else pd.Series(0, index=df.index)
        )

        active_alerts = int(detected.sum())

        avg_temperature = None
        if "temperature_c" in df.columns:
            temp = pd.to_numeric(
                df["temperature_c"], errors="coerce"
            )
            if temp.notna().any():
                avg_temperature = round(float(temp.mean()), 2)

        # Recent AI alerts
        alerts = df.loc[detected == 1].copy()

        if "timestamp" in alerts.columns:
            alerts = alerts.sort_values(
                "timestamp", ascending=False
            )

        recent_alerts = []

        for _, row in alerts.head(5).iterrows():
            recent_alerts.append({
                "device_id": str(row.get("device_id", "Unknown")),
                "timestamp": (
                    row["timestamp"].isoformat()
                    if pd.notna(row.get("timestamp"))
                    else None
                ),
                "anomaly_score": (
                    float(row["anomaly_score"])
                    if pd.notna(row.get("anomaly_score"))
                    else None
                ),
                "anomaly_type": str(
                    row.get("anomaly_type", "AI detected anomaly")
                )
            })

        # Temperature trend
        trend = []

        if (
            "temperature_c" in df.columns
            and "timestamp" in df.columns
        ):
            temp_df = df[
                ["timestamp", "temperature_c"]
            ].copy()

            temp_df["temperature_c"] = pd.to_numeric(
                temp_df["temperature_c"], errors="coerce"
            )

            temp_df = temp_df.dropna()

            if not temp_df.empty:
                hourly = (
                    temp_df.set_index("timestamp")
                    .sort_index()
                    .resample("1h")["temperature_c"]
                    .mean()
                    .dropna()
                    .tail(24)
                )

                trend = [
                    {
                        "time": timestamp.strftime("%H:%M"),
                        "temperature": round(float(value), 2)
                    }
                    for timestamp, value in hourly.items()
                ]

        return jsonify({
            "status": "success",
            "data_source": "simulated CampusX dataset",
            "total_devices": total_devices,
            "active_alerts": active_alerts,
            "avg_temperature": avg_temperature,
            "recent_alerts": recent_alerts,
            "temperature_trend": trend
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500



@app.route("/api/alerts")
def alerts():
    try:
        df = load_data()

        required_columns = ["predicted_anomaly", "anomaly_type"]
        for column in required_columns:
            if column not in df.columns:
                raise ValueError(f"{column} column is missing")

        # 1. Select records detected as anomalies
        detected = (
            pd.to_numeric(df["predicted_anomaly"], errors="coerce")
            .fillna(0)
            .astype(int)
        )

        alerts_df = df.loc[detected == 1].copy()

        # 2. Sort by timestamp
        if "timestamp" in alerts_df.columns:
            alerts_df["timestamp"] = pd.to_datetime(
                alerts_df["timestamp"], errors="coerce"
            )
            alerts_df = alerts_df.sort_values(
                "timestamp", ascending=False
            )

        total_alerts = len(alerts_df)

        # 3. Count anomaly types
        anomaly_types = (
            alerts_df["anomaly_type"]
            .fillna("Unknown")
            .astype(str)
            .replace("", "Unknown")
        )

        anomaly_types = anomaly_types.replace(
            "Normal", "Normal (label mismatch)"
        )

        type_counts = {
            str(name): int(count)
            for name, count in anomaly_types.value_counts().items()
        }

        # 4. Return latest 100 alerts
        latest_alerts = alerts_df.head(100)

        def json_safe(value):
            if pd.isna(value):
                return None

            if hasattr(value, "item"):
                value = value.item()

            if isinstance(value, (int, float)):
                return value

            return str(value)

        alerts_list = []

        for _, row in latest_alerts.iterrows():

            timestamp = row.get("timestamp")
            anomaly_type = str(row.get("anomaly_type", "Unknown"))

            if anomaly_type == "Normal":
                description = (
                    "Model flagged this record as anomalous, "
                    "but its recorded anomaly type is Normal."
                )
            else:
                description = anomaly_type

            score = pd.to_numeric(
                row.get("anomaly_score"), errors="coerce"
            )

            alerts_list.append({
                "device_id": str(row.get("device_id", "Unknown")),
                "device_type": str(row.get("device_type", "Unknown")),
                "lab_id": str(row.get("lab_id", "Unknown")),

                "timestamp": (
                    timestamp.isoformat()
                    if pd.notna(timestamp) else None
                ),

                "anomaly_type": anomaly_type,
                "alert_description": description,

                "anomaly_score": (
                    float(score) if pd.notna(score) else None
                ),

                "temperature_c": json_safe(row.get("temperature_c")),
                "humidity_pct": json_safe(row.get("humidity_pct")),
                "power_kw": json_safe(row.get("power_kw")),
                "airflow_mps": json_safe(row.get("airflow_mps"))
            })

        return jsonify({
            "status": "success",
            "data_source": "simulated CampusX dataset",
            "total_alerts": total_alerts,
            "returned_count": len(alerts_list),
            "type_counts": type_counts,
            "alerts": alerts_list
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


@app.route("/api/insider-threat")
def insider_threat():
    try:
        insider_path = os.path.join(
            BASE_DIR, "dataset", "insider_risk_results.csv"
        )

        if not os.path.exists(insider_path):
            raise FileNotFoundError("Insider Threat results not found")

        df = pd.read_csv(insider_path)

        # 1. Basic statistics
        total = len(df)

        normal = int(
            (df["anomaly_status"] == "Normal").sum()
        )

        anomalies = int(
            (df["anomaly_status"] == "Anomaly").sum()
        )

        # 2. Status distribution
        status_distribution = {
            str(key): int(value)
            for key, value in
            df["anomaly_status"].value_counts().items()
        }

        # 3. Behavioral features
        behavior_features = [
            "email_count",
            "unique_recipients",
            "avg_email_size",
            "total_email_size",
            "total_attachments",
            "night_emails",
            "weekend_emails",
            "avg_recipients"
        ]

        numeric_features = df[behavior_features].apply(
            pd.to_numeric, errors="coerce"
        )

        # 4. Compare median behavior: Normal vs Anomaly
        normal_mask = df["anomaly_status"] == "Normal"
        anomaly_mask = df["anomaly_status"] == "Anomaly"

        normal_median = numeric_features.loc[
            normal_mask
        ].median()

        anomaly_median = numeric_features.loc[
            anomaly_mask
        ].median()

        def safe_number(value):
            if pd.isna(value):
                return None
            return round(float(value), 2)

        behavior_comparison = []

        for feature in behavior_features:
            behavior_comparison.append({
                "feature": feature,
                "normal": safe_number(normal_median[feature]),
                "anomaly": safe_number(anomaly_median[feature])
            })

        # 5. Feature correlation matrix
        correlation = numeric_features.corr()

        correlation_matrix = []

        for feature in behavior_features:
            row = {"feature": feature}

            for other_feature in behavior_features:
                row[other_feature] = safe_number(
                    correlation.loc[feature, other_feature]
                )

            correlation_matrix.append(row)

        # 6. Top 10 employees by priority score
        df["priority_score"] = pd.to_numeric(
            df["priority_score"], errors="coerce"
        )

        top_employees = df.sort_values(
            "priority_score", ascending=False
        ).head(10)

        top_risk_employees = top_employees[
            [
                "user_id",
                "employee_name",
                "anomaly_status",
                "anomaly_score",
                "priority_score",
                "risk_level"
            ]
        ].fillna("").to_dict(orient="records")

        # 7. Full employee table (top 100)
        employees = df.sort_values(
            "priority_score", ascending=False
        ).head(100)

        records = employees[
            [
                "user_id",
                "employee_name",
                "anomaly_status",
                "anomaly_score",
                "priority_score",
                "risk_level"
            ]
        ].fillna("").to_dict(orient="records")

        return jsonify({
            "status": "success",
            "total_employees": total,
            "normal_employees": normal,
            "anomalies": anomalies,
            "status_distribution": status_distribution,
            "behavior_comparison": behavior_comparison,
            "correlation_matrix": correlation_matrix,
            "top_risk_employees": top_risk_employees,
            "employees": records
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500



if __name__ == "__main__":
    app.run(debug=True, port=5000)

