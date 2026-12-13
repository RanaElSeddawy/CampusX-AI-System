
import pandas as pd

# Load CampusX dataset
df = pd.read_csv("dataset/campusx_sensor_data.csv")

print("========== DATASET OVERVIEW ==========")

print("Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())

print("\n========== DEVICE SUMMARY ==========")

print(
    df.groupby("device_id").agg(
        total_records=("device_id", "count"),
        anomalies=("anomaly", "sum")
    )
)

print("\n========== ANOMALY TYPES ==========")

print(df["anomaly_type"].value_counts())

print("\n========== DUPLICATES ==========")

print("Duplicate rows:", df.duplicated().sum())

print("\n========== DATA TYPES ==========")

print(df.dtypes)

print("\nDataset inspection completed!")

