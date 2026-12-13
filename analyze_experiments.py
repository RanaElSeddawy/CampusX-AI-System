import pandas as pd

# 1. LOAD RESULTS
baseline = pd.read_csv("dataset/Model_1_Baseline_results.csv")
reduced = pd.read_csv("dataset/Model_2_Reduced_results.csv")
behavioral = pd.read_csv("dataset/Model_3_Behavioral_results.csv")


# 2. PREPARE EACH MODEL
baseline = baseline[[
    "user_id", "employee_name", "anomaly_status", "anomaly_score"
]].rename(columns={
    "anomaly_status": "baseline_status",
    "anomaly_score": "baseline_score"
})

reduced = reduced[[
    "user_id", "anomaly_status", "anomaly_score"
]].rename(columns={
    "anomaly_status": "reduced_status",
    "anomaly_score": "reduced_score"
})

behavioral = behavioral[[
    "user_id", "anomaly_status", "anomaly_score"
]].rename(columns={
    "anomaly_status": "behavioral_status",
    "anomaly_score": "behavioral_score"
})


# 3. MERGE RESULTS
comparison = baseline.merge(
    reduced,
    on="user_id"
).merge(
    behavioral,
    on="user_id"
)


# 4. CREATE FLAGS
comparison["baseline_flag"] = (
    comparison["baseline_status"] == "Anomaly"
)

comparison["reduced_flag"] = (
    comparison["reduced_status"] == "Anomaly"
)

comparison["behavioral_flag"] = (
    comparison["behavioral_status"] == "Anomaly"
)

comparison["models_detected"] = (
    comparison["baseline_flag"].astype(int)
    + comparison["reduced_flag"].astype(int)
    + comparison["behavioral_flag"].astype(int)
)


# 5. CLASSIFY EMPLOYEES
def classify_employee(row):

    b1 = row["baseline_flag"]
    b2 = row["reduced_flag"]
    b3 = row["behavioral_flag"]

    if b1 and b2 and b3:
        return "Detected by All Models"

    if b1 and b2 and not b3:
        return "Baseline + Reduced"

    if b1 and b3 and not b2:
        return "Baseline + Behavioral"

    if b2 and b3 and not b1:
        return "Reduced + Behavioral"

    if b1:
        return "Baseline Only"

    if b2:
        return "Reduced Only"

    if b3:
        return "Behavioral Only"

    return "Normal in All Models"


comparison["group"] = comparison.apply(
    classify_employee,
    axis=1
)

# 6. SUMMARY
print("\n" + "=" * 65)
print("EXPERIMENT ANALYSIS")
print("=" * 65)

print("\nEmployee Distribution:")
print(
    comparison["group"]
    .value_counts()
    .to_string()
)


# 7. EMPLOYEES DETECTED BY ALL MODELS
all_models = comparison[
    comparison["group"] == "Detected by All Models"
].copy()

all_models = all_models.sort_values(
    "baseline_score",
    ascending=True
)

print("\n" + "=" * 65)
print("EMPLOYEES DETECTED BY ALL MODELS")
print("=" * 65)

print(
    all_models[
        ["user_id", "employee_name",
         "baseline_score", "reduced_score",
         "behavioral_score"]
    ].to_string(index=False)
)

# 8. EMPLOYEES DETECTED ONLY BY BEHAVIORAL MODEL
behavioral_only = comparison[
    comparison["group"] == "Behavioral Only"
].copy()

print("\n" + "=" * 65)
print("BEHAVIORAL MODEL ONLY")
print("=" * 65)

print(
    behavioral_only[
        ["user_id", "employee_name",
         "baseline_score", "reduced_score",
         "behavioral_score"]
    ].to_string(index=False)
)

# 9. EMPLOYEES DETECTED BY ONLY ONE MODEL
single_model = comparison[
    comparison["group"].isin([
        "Baseline Only",
        "Reduced Only",
        "Behavioral Only"
    ])
].copy()

print("\n" + "=" * 65)
print("EMPLOYEES DETECTED BY ONLY ONE MODEL")
print("=" * 65)

print(
    single_model[
        ["user_id", "employee_name", "group",
         "baseline_score", "reduced_score",
         "behavioral_score"]
    ].to_string(index=False)
)

# 10. SAVE ANALYSIS
comparison.to_csv(
    "dataset/anomaly_disagreement_analysis.csv",
    index=False
)

all_models.to_csv(
    "dataset/consistent_anomalies.csv",
    index=False
)

behavioral_only.to_csv(
    "dataset/behavioral_only_employees.csv",
    index=False
)

print("\n" + "=" * 65)
print("ANALYSIS COMPLETED")
print("=" * 65)

print("\nFiles created:")
print("1. anomaly_disagreement_analysis.csv")
print("2. consistent_anomalies.csv")
print("3. behavioral_only_employees.csv")
