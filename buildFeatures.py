import pandas as pd
import os


# 1. PROJECT PATHS
DATASET_PATH = "dataset"
email_path = os.path.join(DATASET_PATH, "email.csv")
psych_path = os.path.join(DATASET_PATH, "psychometric.csv")
output_path = os.path.join(DATASET_PATH, "user_features.csv")


# 2. LOAD EMAIL DATA
print("=" * 60)
print("INSIDER GUARD - FEATURE ENGINEERING")
print("=" * 60)
print("\nLoading email dataset...")

emails = pd.read_csv(
    email_path,
    usecols=["date", "user", "to", "size", "attachments"],
    low_memory=False
)

print("Email dataset loaded successfully!")
print("Total emails:", len(emails))


# 3. DATA CLEANING
print("\nCleaning data...")
emails["date"] = pd.to_datetime(
    emails["date"],
    errors="coerce"
)

emails["size"] = pd.to_numeric(
    emails["size"],
    errors="coerce"
)

emails["attachments"] = pd.to_numeric(
    emails["attachments"],
    errors="coerce"
)

emails["size"] = emails["size"].fillna(0)
emails["attachments"] = emails["attachments"].fillna(0)

emails["user"] = emails["user"].astype("string").str.strip()

emails = emails.dropna(subset=["date", "user"])

emails = emails[emails["user"] != ""]


# 4. TIME FEATURES
print("\nExtracting time features...")
emails["hour"] = emails["date"].dt.hour
emails["day_of_week"] = emails["date"].dt.dayofweek

# Night activity: 10 PM to 6 AM
emails["is_night"] = (
    (emails["hour"] >= 22) |
    (emails["hour"] < 6)
).astype(int)

# Weekend activity: Saturday and Sunday
emails["is_weekend"] = (
    emails["day_of_week"].isin([5, 6])
).astype(int)

# 5. RECIPIENT FEATURES
def count_recipients(value):

    if pd.isna(value):
        return 0

    value = str(value).strip()

    if value == "":
        return 0

    recipients = value.replace(";", ",").split(",")

    recipients = [
        recipient.strip()
        for recipient in recipients
        if recipient.strip() != ""
    ]

    return len(recipients)


emails["recipient_count"] = emails["to"].apply(
    count_recipients
)

# 6. FEATURE ENGINEERING
print("\nCreating user behavior features...")
features = emails.groupby("user").agg(
    email_count=("date", "count"),
    unique_recipients=("to", "nunique"),
    avg_email_size=("size", "mean"),
    total_email_size=("size", "sum"),
    total_attachments=("attachments", "sum"),
    night_emails=("is_night", "sum"),
    weekend_emails=("is_weekend", "sum"),
    avg_recipients=("recipient_count", "mean")
).reset_index()

# 7. RENAME USER COLUMN
features.rename(
    columns={"user": "user_id"},
    inplace=True
)

# 8. LOAD PSYCHOMETRIC DATA
print("\nLoading psychometric dataset...")
psych = pd.read_csv(psych_path)

# Fix the column name 0 to O
psych.rename(
    columns={"0": "O", 0: "O"},
    inplace=True
)

# Clean user IDs
psych["user_id"] = (
    psych["user_id"]
    .astype("string")
    .str.strip()
)

# Remove duplicate users if any
psych = psych.drop_duplicates(
    subset="user_id"
)


# 9. MERGE DATASETS
print("\nMerging email and psychometric data...")
features["user_id"] = (
    features["user_id"]
    .astype("string")
    .str.strip()
)
final_data = features.merge(
    psych,
    on="user_id",
    how="left"
)

# 10. DATA VALIDATION

print("\nChecking final dataset...")
print("Total users:", len(final_data))
matched_users = final_data["O"].notna().sum()
unmatched_users = final_data["O"].isna().sum()
print("Users with psychometric data:", matched_users)
print("Users without psychometric data:", unmatched_users)

# 11. SAVE FINAL DATASET
final_data.to_csv(
    output_path,
    index=False
)

# 12. DISPLAY RESULTS
print("\n" + "=" * 60)
print("FEATURE ENGINEERING COMPLETED SUCCESSFULLY")
print("=" * 60)
print("\nDataset Shape:")
print(final_data.shape)
print("\nColumns:")
print(final_data.columns.tolist())
print("\nFirst 10 Users:")
print(final_data.head(10).to_string(index=False))
print("\nMissing Values:")
print(final_data.isnull().sum())
print("\nSaved File:")
print(output_path)
print("\nProcess Finished!")
