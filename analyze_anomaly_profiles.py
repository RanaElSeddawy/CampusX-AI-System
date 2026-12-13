import pandas as pd

# 1. LOAD DATA
features = pd.read_csv("dataset/user_features.csv")
comparison = pd.read_csv(
    "dataset/anomaly_disagreement_analysis.csv"
)

# Merge employee features with experiment results
df = comparison.merge(
    features,
    on=["user_id", "employee_name"],
    how="left"
)

# 2. SELECT FEATURES FOR ANALYSIS
behavior_features = [
    "email_count",
    "unique_recipients",
    "avg_email_size",
    "total_attachments",
    "night_emails",
    "weekend_emails",
    "avg_recipients"
]

# Add ratios
df["night_email_ratio"] = (
    df["night_emails"] / df["email_count"].replace(0, 1)
)
df["weekend_email_ratio"] = (
    df["weekend_emails"] / df["email_count"].replace(0, 1)
)
behavior_features += [
    "night_email_ratio",
    "weekend_email_ratio"
]

# 3. SELECT GROUPS
consistent = df[
    df["group"] == "Detected by All Models"
]
behavioral_only = df[
    df["group"] == "Behavioral Only"
]
normal = df[
    df["group"] == "Normal in All Models"
]

# 4. GROUP SUMMARY
groups = {
    "Normal in All Models": normal,
    "Detected by All Models": consistent,
    "Behavioral Only": behavioral_only
}
summary = []
for group_name, group_df in groups.items():
    for feature in behavior_features:
        summary.append({
            "Group": group_name,
            "Feature": feature,
            "Mean": group_df[feature].mean(),
            "Median": group_df[feature].median()
        })

summary_df = pd.DataFrame(summary)

print("\n" + "=" * 70)
print("BEHAVIORAL PROFILE COMPARISON")
print("=" * 70)
print(
    summary_df.round(3).to_string(index=False)
)

summary_df.to_csv(
    "dataset/anomaly_profile_summary.csv",
    index=False
)

# 5. BEHAVIORAL ONLY EMPLOYEES
print("\n" + "=" * 70)
print("BEHAVIORAL ONLY - EMPLOYEE DETAILS")
print("=" * 70)

behavioral_details = behavioral_only[
    ["user_id", "employee_name"]
    + behavior_features
    + [
        "baseline_score",
        "reduced_score",
        "behavioral_score"
    ]
].sort_values(
    "behavioral_score",
    ascending=True
)

print(
    behavioral_details.round(4).to_string(index=False)
)

behavioral_details.to_csv(
    "dataset/behavioral_only_profiles.csv",
    index=False
)

# 6. CONSISTENT ANOMALIES
print("\n" + "=" * 70)
print("CONSISTENT ANOMALIES - EMPLOYEE DETAILS")
print("=" * 70)

consistent_details = consistent[
    ["user_id", "employee_name"]
    + behavior_features
    + [
        "baseline_score",
        "reduced_score",
        "behavioral_score"
    ]
].sort_values(
    "baseline_score",
    ascending=True
)

print(
    consistent_details.round(4).to_string(index=False)
)

consistent_details.to_csv(
    "dataset/consistent_anomaly_profiles.csv",
    index=False
)

# 7. FINAL
print("\n" + "=" * 70)
print("PROFILE ANALYSIS COMPLETED")
print("=" * 70)

print("\nFiles created:")
print("1. anomaly_profile_summary.csv")
print("2. behavioral_only_profiles.csv")
print("3. consistent_anomaly_profiles.csv")
